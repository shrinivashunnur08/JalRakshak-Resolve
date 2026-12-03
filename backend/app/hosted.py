"""Isolated hosted simulation entrypoint. Local app.main is unchanged."""
import os
from pathlib import Path
from starlette.requests import Request
from starlette.websockets import WebSocket
from starlette.responses import JSONResponse
from starlette.staticfiles import StaticFiles

origin = (os.getenv("JR_ALLOWED_ORIGIN") or os.getenv("RENDER_EXTERNAL_URL") or "").rstrip("/")
if not origin.startswith("https://"):
    raise RuntimeError("Set JR_ALLOWED_ORIGIN to the service HTTPS origin")
os.environ["JR_ALLOWED_ORIGIN"] = origin
os.environ["JR_COOKIE_SECURE"] = "true"
os.environ.setdefault("JR_DATABASE_PATH", str(Path(__file__).resolve().parents[1] / "data" / "hosted-demo.db"))

from .main import app
from .db import atomic, connection, init_db
from .auth import HASHER, audit, make_user, optional_user, verify_password

DEMO_USER = "demo-supervisor"
AI_USER = "ai-supervisor"
AI_ENABLED = os.getenv("JR_HOSTED_AI_ENABLED", "false").lower() == "true"

# The original supervisor secret is retained for compatibility. Additional roles
# are opt-in through private environment variables, never source-controlled.
MANAGED_ACCOUNTS = (
    (DEMO_USER, "supervisor", "JR_DEMO_PASSWORD", True),
    ("demo-admin", "admin", "JR_ADMIN_PASSWORD", False),
    ("demo-operator", "operator", "JR_OPERATOR_PASSWORD", False),
    ("demo-technician", "technician", "JR_TECHNICIAN_PASSWORD", False),
    (AI_USER, "supervisor", "JR_AI_PASSWORD", AI_ENABLED),
)

def initialize_hosted_accounts():
    configured = []
    for username, role, variable, required in MANAGED_ACCOUNTS:
        password = os.getenv(variable, "")
        if username == AI_USER and not AI_ENABLED:
            password = ""
        if (required or password) and not 12 <= len(password) <= 128:
            raise RuntimeError(variable + " must contain 12–128 characters")
        configured.append((username, role, password))
    passwords = [p for _, _, p in configured if p]
    if len(set(passwords)) != len(passwords):
        raise RuntimeError("Hosted accounts require distinct passwords")
    init_db()
    for username, role, password in configured:
        with connection() as db:
            existing = db.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if existing is None:
            if password:
                make_user(username, password, role)
            continue
        if existing["role"] != role:
            raise RuntimeError("Unexpected role for managed hosted account: " + username)
        # Reconcile configured credentials on startup. Disabling a secret removes
        # access; rotation revokes existing sessions. Preserve IDs and records.
        changed = bool(password) and not verify_password(existing["password_hash"], password)
        active = bool(password)
        if changed or bool(existing["active"]) != active:
            with connection() as db, atomic(db):
                password_hash = HASHER.hash(password) if changed else existing["password_hash"]
                db.execute("UPDATE users SET password_hash=?, active=? WHERE id=?",
                           (password_hash, int(active), existing["id"]))
                db.execute("DELETE FROM sessions WHERE user_id=?", (existing["id"],))
                db.execute("DELETE FROM login_attempts WHERE username=?", (username,))
                audit(db, None, "HOSTED_ACCOUNT_RECONFIGURED", "user", existing["id"], {"active": active})

initialize_hosted_accounts()

class HostedGuard:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        kind = scope.get("type")
        path = scope.get("path", "").rstrip("/")
        ai_path = path == "/api/voice/live" or path.endswith(("/gemini-critique", "/gemini-specialists"))
        if kind in ("http", "websocket") and ai_path:
            request = Request(scope) if kind == "http" else WebSocket(scope, receive, send)
            user = optional_user(request) if AI_ENABLED else None
            if not user or user["username"] != AI_USER:
                if kind == "http":
                    await JSONResponse({"detail": "Gemini access requires the authorized AI evaluation account."}, status_code=403)(scope, receive, send)
                else:
                    await send({"type": "websocket.close", "code": 1008})
                return
        if kind == "http" and path == "/api/change-password":
            await JSONResponse({"detail": "Hosted account passwords are managed by the service administrator."}, status_code=403)(scope, receive, send)
            return
        await self.app(scope, receive, send)

app.add_middleware(HostedGuard)
# Mount last, so existing API and WebSocket routes retain precedence.
static_dir = Path(os.getenv("JR_FRONTEND_DIST", "/app/frontend/dist"))
app.mount("/", StaticFiles(directory=static_dir, html=True), name="field-dossier")
