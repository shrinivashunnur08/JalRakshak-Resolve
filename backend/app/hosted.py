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
from .db import connection, init_db
from .auth import make_user, optional_user

DEMO_USER = "demo-supervisor"
AI_USER = "ai-supervisor"
AI_ENABLED = os.getenv("JR_HOSTED_AI_ENABLED", "false").lower() == "true"

def ensure_account(username, variable):
    password = os.getenv(variable, "")
    if not 12 <= len(password) <= 128:
        raise RuntimeError(variable + " must contain 12–128 characters")
    with connection() as db:
        existing = db.execute("SELECT role, active FROM users WHERE username=?", (username,)).fetchone()
    if existing is None:
        make_user(username, password, "supervisor")
    elif existing["role"] != "supervisor" or not existing["active"]:
        raise RuntimeError("Unexpected hosted demo account state")

init_db()
ensure_account(DEMO_USER, "JR_DEMO_PASSWORD")
if AI_ENABLED:
    if os.getenv("JR_AI_PASSWORD") == os.getenv("JR_DEMO_PASSWORD"):
        raise RuntimeError("Use different demo and private AI passwords")
    ensure_account(AI_USER, "JR_AI_PASSWORD")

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
                    await JSONResponse({"detail": "Hosted AI access is restricted to the private evaluation account."}, status_code=403)(scope, receive, send)
                else:
                    await send({"type": "websocket.close", "code": 1008})
                return
        if kind == "http" and path == "/api/change-password":
            await JSONResponse({"detail": "Password changes are disabled for hosted demonstration accounts."}, status_code=403)(scope, receive, send)
            return
        await self.app(scope, receive, send)

app.add_middleware(HostedGuard)
# Mount last, so existing API and WebSocket routes retain precedence.
static_dir = Path(os.getenv("JR_FRONTEND_DIST", "/app/frontend/dist"))
app.mount("/", StaticFiles(directory=static_dir, html=True), name="field-dossier")
