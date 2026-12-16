"""AI feature routes — (EOQ sensitivity surface removed)."""
from __future__ import annotations

from flask import Blueprint

ai_bp = Blueprint("ai", __name__, url_prefix="/ai")

# EOQ sensitivity surface endpoint removed - charts removed from EOQ page