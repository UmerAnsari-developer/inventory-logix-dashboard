"""Email delivery for the app (password reset links).

Sends through the Resend HTTP API first (works on platforms that block
outbound SMTP ports, e.g. Render free tier), then falls back to stdlib
``smtplib``. When neither is configured the sender logs and returns False,
letting the caller surface the reset link in the UI instead.

The ``send_password_reset`` method sends an HTML email with the
InventoryLogix logo embedded as an inline image so it appears directly in
the user's email client without being blocked.
"""
from __future__ import annotations

import base64
import json
import logging
import re
import smtplib
import urllib.error
import urllib.request
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr

from flask import current_app

LOGGER = logging.getLogger(__name__)

_RESEND_API_URL = "https://api.resend.com/emails"
_RESEND_KEY_RE = re.compile(r"re_[A-Za-z0-9_]{16,}")


def _redact_key(text: str) -> str:
    """Mask Resend API keys so failed-request logs never leak credentials."""
    return _RESEND_KEY_RE.sub("re_***", text)


def _logo_attachment() -> list[dict]:
    """Inline logo for the Resend API, referenced as ``cid:logo`` in the HTML."""
    try:
        with open(current_app.static_folder + "/img/logo.svg", "rb") as f:
            return [{
                "filename": "logo.svg",
                "content": base64.b64encode(f.read()).decode(),
                "content_type": "image/svg+xml",
                "content_id": "logo",
            }]
    except FileNotFoundError:
        LOGGER.warning("Logo file not found — sending without embedded image.")
        return []


class Mailer:
    """Minimal Resend/SMTP sender backed by app configuration."""

    @staticmethod
    def _embed_logo_img() -> MIMEImage:
        """Read the app logo SVG and return a MIMEImage with a CID."""
        svg_path = current_app.static_folder + "/img/logo.svg"
        with open(svg_path, "rb") as f:
            svg_bytes = f.read()
        img = MIMEImage(svg_bytes, _subtype="svg")
        # Content-ID must NOT include angle brackets; Mailer will add them.
        img.add_header("Content-ID", "<logo>")
        img.add_header("Content-Disposition", "inline", filename="logo.svg")
        return img

    @staticmethod
    def _post_resend(payload: dict) -> bool:
        api_key = (current_app.config.get("RESEND_API_KEY") or "").strip()
        if not api_key:
            return False
        req = urllib.request.Request(
            _RESEND_API_URL,
            data=json.dumps(payload).encode(),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
                # Resend's API is behind Cloudflare, which rejects urllib's default UA.
                "User-Agent": "InventoryLogix/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                return 200 <= response.status < 300
        except urllib.error.HTTPError as exc:
            LOGGER.error(
                "Resend send failed to %s: HTTP %s: %s",
                payload.get("to"), exc.code,
                _redact_key(exc.read().decode("utf-8", "replace")[:300]),
            )
        except Exception as exc:
            LOGGER.error(
                "Resend send failed to %s: %s: %s",
                payload.get("to"), type(exc).__name__, _redact_key(str(exc)),
            )
        return False

    @staticmethod
    def _send_via_resend(to_email: str, subject: str, html: str, plain: str,
                         attachments: list[dict] | None = None) -> bool:
        payload = {
            "from": formataddr(("InventoryLogix", current_app.config["MAIL_FROM"])),
            "to": [to_email],
            "subject": subject,
            "html": html,
            "text": plain,
        }
        if attachments:
            payload["attachments"] = attachments
        return Mailer._post_resend(payload)

    @staticmethod
    def send_password_reset(to_email: str, username: str, reset_link: str) -> bool:
        subject = "Reset your InventoryLogix password"
        html = Mailer._html_body(username, reset_link)
        plain = (
            f"Hi {username},\n\n"
            "You asked to reset your InventoryLogix password. Use the link "
            "below to choose a new one:\n\n"
            f"{reset_link}\n\n"
            f"This link expires within "
            f"{current_app.config['PASSWORD_RESET_TTL_MINUTES']} minutes. If "
            "you didn't request this, you can safely ignore this email.\n\n"
            "— InventoryLogix"
        )

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = formataddr(("InventoryLogix", current_app.config["MAIL_FROM"]))
        msg["To"] = to_email

        # Attach plain‑text version
        msg.attach(MIMEText(plain, "plain"))

        # Attach HTML version with embedded logo
        msg.attach(MIMEText(html, "html"))

        # Attach the logo as an inline image
        try:
            logo_img = Mailer._embed_logo_img()
            msg.attach(logo_img)
        except FileNotFoundError:
            LOGGER.warning("Logo file not found — sending without embedded image.")

        cfg = current_app.config

        # Try Resend first (HTTPS, works when SMTP ports are blocked)
        if (cfg.get("RESEND_API_KEY") or "").strip():
            return Mailer._send_via_resend(
                to_email, subject, html, plain, _logo_attachment()
            )

        # Fallback to SMTP
        if not cfg.get("SMTP_HOST"):
            LOGGER.warning(
                "SMTP not configured — reset email for %s was not sent "
                "(link suppressed from logs).",
                to_email,
            )
            return False

        try:
            with smtplib.SMTP(cfg["SMTP_HOST"], cfg["SMTP_PORT"], timeout=10) as server:
                if cfg.get("MAIL_USE_TLS"):
                    server.starttls()
                if cfg.get("SMTP_USERNAME"):
                    server.login(cfg["SMTP_USERNAME"], cfg["SMTP_PASSWORD"])
                server.sendmail(cfg["MAIL_FROM"], [to_email], msg.as_string())
        except (OSError, smtplib.SMTPException) as exc:
            LOGGER.exception("Failed to send email to %s: %s", to_email, exc)
            return False
        return True

    @staticmethod
    def send_alert(to_emails: list[str], subject: str, body: str) -> bool:
        """Send a plain-text ops alert email (GAP-009). Best-effort: returns
        False on any failure — alert routing must never raise into the caller.

        Uses the SMTP config only; Resend is not used here (it is reset-link
        specific).
        """
        cfg = current_app.config
        if not cfg.get("SMTP_HOST") or not to_emails:
            return False

        msg = MIMEMultipart()
        msg["Subject"] = subject
        msg["From"] = formataddr(("InventoryLogix Alerts", cfg["MAIL_FROM"]))
        msg["To"] = ", ".join(to_emails)
        msg.attach(MIMEText(body, "plain"))

        try:
            with smtplib.SMTP(cfg["SMTP_HOST"], cfg["SMTP_PORT"], timeout=10) as server:
                if cfg.get("MAIL_USE_TLS"):
                    server.starttls()
                if cfg.get("SMTP_USERNAME"):
                    server.login(cfg["SMTP_USERNAME"], cfg["SMTP_PASSWORD"])
                server.sendmail(cfg["MAIL_FROM"], to_emails, msg.as_string())
        except (OSError, smtplib.SMTPException) as exc:
            LOGGER.warning("Alert email to %s failed: %s", to_emails, exc)
            return False
        return True

    @staticmethod
    def _html_body(username: str, reset_link: str) -> str:
        """Render the HTML email body with the embedded logo CID reference."""
        ttl = current_app.config.get("PASSWORD_RESET_TTL_MINUTES", 5)
        return f"""\
        <html>
        <body style="font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; margin: 0; padding: 1rem;">
            <div style="max-width: 600px; margin: 0 auto;">
                <a href="{{ url_for('ui.dashboard') }}" style="display: block; text-decoration: none; color: inherit;">
                    <img src="cid:logo" alt="InventoryLogix" style="width: 40px; margin: 1rem 0 0 0;">
                </a>
                <h2 style="color: #3d997c; text-align: center; margin: 1rem 0;">Reset your password</h2>
                <p style="color: #555; line-height: 1.5;">
                    Hi <strong>{username}</strong>,
                </p>
                <p style="color: #555; line-height: 1.5;">
                    You asked to reset your InventoryLogix password. Use the link
                    below to choose a new one:
                </p>
                <p style="margin: 1rem 0; text-align: center;">
                    <a href="{reset_link}"
                       style="background: #3d997c; color: #fff; padding: 0.75rem 1.5rem;
                              text-decoration: none; border-radius: 4px; font-size: 1rem;">
                        Reset Password
                    </a>
                </p>
                <p style="color: #888; font-size: 0.85rem; line-height: 1.5;">
                    This link expires within <strong>{ttl}</strong> minutes.
                    If you didn't request this, you can safely ignore this email.
                </p>
                <p style="color: #888; font-size: 0.85rem; line-height: 1.5; margin-top: 2rem;">
                    — InventoryLogix
                </p>
            </div>
        </body>
        </html>
        """

    # ── Report submission notification (reuses the same transport/config) ──

    @staticmethod
    def send_report_notification(*, to_email: str, manager_name: str,
                                 employee_name: str, employee_role: str,
                                 report_title: str, priority: str,
                                 report_id: int,
                                 description: str | None = None) -> bool:
        """Notify a reporting manager that a subordinate submitted a report.

        Contains only: employee name/role, title, priority, submission time,
        short description, and a link to the authenticated app. No sensitive
        data (no full descriptions of confidential content, no tokens).
        """
        from datetime import datetime as _dt
        submitted = _dt.now().strftime("%d %b %Y, %H:%M")
        app_url = current_app.config.get("APP_BASE_URL", "") or "/"
        report_url = f"{app_url}/reports/{report_id}" if app_url != "/" else f"/reports/{report_id}"

        subject = f"[{priority.upper()}] Report submitted: {report_title}"
        plain = (
            f"Hi {manager_name},\n\n"
            f"{employee_name} ({employee_role}) submitted a report to you.\n\n"
            f"Title: {report_title}\n"
            f"Priority: {priority}\n"
            f"Submitted: {submitted}\n"
            + (f"Description: {(description or '')[:200]}\n" if description else "")
            + f"\nView it in InventoryLogix: {report_url}\n\n"
            "— InventoryLogix"
        )
        html = f"""\
        <html>
        <body style="font-family: system-ui, sans-serif; margin: 0; padding: 1rem;">
          <div style="max-width: 600px; margin: 0 auto;">
            <h2 style="color: #3d997c; margin: 1rem 0;">New report from your team</h2>
            <p style="color: #555; line-height: 1.5;">
              <strong>{employee_name}</strong> ({employee_role}) submitted a report.
            </p>
            <table style="width:100%;border-collapse:collapse;font-size:0.92rem">
              <tr><td style="padding:4px 8px;color:#888;width:30%">Title</td>
                  <td style="padding:4px 8px;color:#333"><strong>{report_title}</strong></td></tr>
              <tr><td style="padding:4px 8px;color:#888">Priority</td>
                  <td style="padding:4px 8px;color:#333">{priority}</td></tr>
              <tr><td style="padding:4px 8px;color:#888">Submitted</td>
                  <td style="padding:4px 8px;color:#333">{submitted}</td></tr>
            </table>
            <p style="margin: 1rem 0; text-align: center;">
              <a href="{report_url}"
                 style="background: #3d997c; color: #fff; padding: 0.75rem 1.5rem;
                        text-decoration: none; border-radius: 4px; font-size: 1rem;">
                Open InventoryLogix
              </a>
            </p>
            <p style="color: #888; font-size: 0.85rem; margin-top: 2rem;">— InventoryLogix</p>
          </div>
        </body>
        </html>
        """

        cfg = current_app.config
        if (cfg.get("RESEND_API_KEY") or "").strip():
            return Mailer._send_via_resend(to_email, subject, html, plain)

        if not cfg.get("SMTP_HOST"):
            LOGGER.info(
                "SMTP not configured — report notification (report #%s for %s) not sent",
                report_id, to_email,
            )
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = formataddr(("InventoryLogix", cfg["MAIL_FROM"]))
            msg["To"] = to_email
            msg.attach(MIMEText(plain, "plain"))
            msg.attach(MIMEText(html, "html"))
            with smtplib.SMTP(cfg["SMTP_HOST"], cfg["SMTP_PORT"], timeout=10) as server:
                if cfg.get("MAIL_USE_TLS"):
                    server.starttls()
                if cfg.get("SMTP_USERNAME"):
                    server.login(cfg["SMTP_USERNAME"], cfg["SMTP_PASSWORD"])
                server.sendmail(cfg["MAIL_FROM"], [to_email], msg.as_string())
            return True
        except (OSError, smtplib.SMTPException) as exc:
            LOGGER.exception("Failed to send report notification to %s: %s", to_email, exc)
            return False