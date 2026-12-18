"""Authentication blueprint — login, register, logout."""
from __future__ import annotations

import os
from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import limiter
from ..repositories import UserRepository
from ..services import AuthService
from ..services.auth_service import AuthError

auth_bp = Blueprint("auth", __name__, url_prefix="/auth", template_folder="../templates")


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(_role_home(current_user.role))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        try:
            auth_result = AuthService.authenticate(
                username, password,
                ip=request.remote_addr,
                user_agent=request.headers.get("User-Agent")
            )
        except AuthError as exc:
            flash(str(exc), "error")
            return render_template("auth/login.html", username=username), 401
        # Get proper User object for Flask-Login
        user = UserRepository.find_by_id(auth_result["id"])
        if not user:
            flash("Authentication failed", "error")
            return render_template("auth/login.html", username=username), 401
        # No remember cookie: only the browser-session cookie is set, so
        # closing the browser always ends the login.
        login_user(user)
        # Store session_token in Flask session for logout
        session_token = auth_result.get("session_token")
        if session_token:
            from flask import session
            session["session_token"] = session_token
        # Warm caches so first page load is fast
        try:
            from ..utils.cache import global_cache
            from ..repositories import SettingsRepository
            stored = SettingsRepository.all(user.id)
            global_cache.set(f"settings:{user.id}", stored)
            global_cache.invalidate("reorder_count")
        except Exception:
            pass
        flash(f"Welcome back, {user.username}!", "success")
        return redirect(_role_home(user.role))
    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
@limiter.limit("5 per minute")
def register():
    if current_user.is_authenticated:
        return redirect(url_for("ui.dashboard"))
    if request.method == "POST":
        payload = {
            "username": request.form.get("username", ""),
            "email": request.form.get("email", ""),
            "password": request.form.get("password", ""),
        }
        try:
            AuthService.register(**payload, role="viewer")
        except AuthError as exc:
            flash(str(exc), "error")
            return render_template("auth/register.html", form=payload), 400
        flash("Account created — you are signed up as a Viewer. Please log in.", "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html", form={})


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(_role_home(current_user.role))
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        try:
            result = AuthService.request_password_reset(
                email, host_url=request.host_url, ip=request.remote_addr
            )
        except AuthError as exc:
            flash(str(exc), "error")
            return render_template("auth/forgot_password.html", email=email), 400
        
        if not result.get("user_found"):
            flash("Email not found in our records.", "error")
        elif result.get("delivered"):
            flash("Reset password link has been sent to your email.", "success")
        else:
            flash("Reset link generated (email delivery failed).", "warning")
        
        # Show reset link in UI when email delivery fails (dev fallback) or when explicitly enabled
        show_reset_link = (current_app.debug and not result.get("delivered")) or os.environ.get("SHOW_RESET_LINK_IN_UI", "false").lower() == "true"
        return render_template(
            "auth/forgot_password.html",
            email="",
            reset_link=result.get("reset_link") if show_reset_link else "",
        )
    return render_template("auth/forgot_password.html", email="", reset_link="")


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
@limiter.limit("5 per hour")
def reset_password(token: str):
    if current_user.is_authenticated:
        return redirect(_role_home(current_user.role))

    # Validate the token on GET too: an expired or used link must never
    # render the password-setup form (it would only fail on submit).
    from ..services.auth_service import AuthError
    from ..repositories import UserRepository
    import hashlib
    from datetime import datetime
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    row = UserRepository.find_valid_reset_token(token_hash)
    token_state = "ok"
    if not row or row.get("used"):
        token_state = "invalid"
    elif row["expires_at"] is None:
        token_state = "invalid"
    else:
        exp = row["expires_at"]
        now = datetime.utcnow()
        if exp.tzinfo is not None:  # DB returned TIMESTAMPTZ despite schema
            from datetime import timezone
            now = datetime.now(timezone.utc).replace(tzinfo=None)
        if exp <= now:
            token_state = "expired"

    if request.method == "POST":
        if token_state != "ok":
            flash("This reset link is invalid or has expired. Please request a new one.", "error")
            return redirect(url_for("auth.forgot_password"))
        new_password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        if new_password != confirm:
            flash("Passwords do not match.", "error")
            return render_template(
                "auth/reset_password.html", token=token
            ), 400
        try:
            AuthService.reset_password(token, new_password, ip=request.remote_addr)
        except AuthError as exc:
            flash(str(exc), "error")
            return render_template(
                "auth/reset_password.html", token=token
            ), 400
        flash("Password updated — please log in.", "success")
        return redirect(url_for("auth.login"))

    if token_state == "expired":
        flash("This reset link has expired (5-minute limit). Please request a new one.", "error")
        return redirect(url_for("auth.forgot_password"))
    if token_state == "invalid":
        flash("This reset link is invalid or has already been used.", "error")
        return redirect(url_for("auth.forgot_password"))
    return render_template("auth/reset_password.html", token=token)


@auth_bp.route("/check-username")
@limiter.limit("30 per minute")
def check_username():
    """AJAX endpoint: return {available: bool} for a username."""
    username = request.args.get("username", "").strip()
    if len(username) < 3:
        return jsonify({"available": False, "reason": "too_short"})
    exists = UserRepository.find_by_username(username.lower())
    return jsonify({"available": exists is None})


@auth_bp.route("/check-email")
@limiter.limit("30 per minute")
def check_email():
    """AJAX endpoint: return {available: bool} for an email."""
    email = request.args.get("email", "").strip()
    if "@" not in email:
        return jsonify({"available": False, "reason": "invalid"})
    exists = UserRepository.find_by_email(email.lower())
    return jsonify({"available": exists is None})


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    # End session tracking
    from flask import session
    session_token = session.pop("session_token", None)
    if session_token:
        UserRepository.end_session(session_token)
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("ui.dashboard"))


def _role_home(role: str) -> str:
    """Return the role-appropriate main page used after login."""
    return url_for("ui.dashboard")
