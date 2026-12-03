"""Local-only demo authentication. Identity and role are derived server-side.
Not a production identity provider. Sessions are random, stored as SHA256 hashes.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import os
import secrets
from fastapi import Request, WebSocket
from . import seed
from .common import open_db, utc, DomainError

COOKIE = 'jalrakshak_demo_session'
SESSION_HOURS = 8
TIERS = {'operator': 2, 'supervisor': 3}

@dataclass(frozen=True)
class Principal:
    user_id: str
    role: str
    session_id: str

    @property
    def tier(self):
        return TIERS.get(self.role, -1)


def _conn():
    return seed.APPDB


def _hash(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def demo_login(username, pin):
    user = (username or '').strip().lower()
    if user not in TIERS:
        raise DomainError('Invalid demo credentials', 401)
    configured = os.environ.get('DEMO_'+user.upper()+'_PIN', '246810' if user == 'operator' else '135790')
    if not hmac.compare_digest(pin or '', configured):
        raise DomainError('Invalid demo credentials', 401)
    token = secrets.token_urlsafe(40)
    expires = (datetime.now(timezone.utc) + timedelta(hours=SESSION_HOURS)).isoformat()
    with open_db(_conn(), True) as db:
        db.execute('INSERT INTO demo_session(token_hash,user_id,role,created_at,expires_at) VALUES(?,?,?,?,?)',
                   (_hash(token),user,user,utc(),expires))
    return token, Principal(user,user,_hash(token)[:12])


def get_principal(token):
    if not token:
        raise DomainError('Please sign in to the local demo', 401)
    with open_db(_conn()) as db:
        row = db.execute('SELECT * FROM demo_session WHERE token_hash=?',(_hash(token),)).fetchone()
    if not row or datetime.fromisoformat(row['expires_at']) <= datetime.now(timezone.utc):
        raise DomainError('Demo session expired. Sign in again.', 401)
    return Principal(row['user_id'],row['role'],row['token_hash'][:12])


def from_request(request: Request):
    return get_principal(request.cookies.get(COOKIE))


def from_websocket(ws: WebSocket):
    return get_principal(ws.cookies.get(COOKIE))


def logout(token):
    if not token: return
    with open_db(_conn(), True) as db:
        db.execute('DELETE FROM demo_session WHERE token_hash=?', (_hash(token),))


def require_role(principal, tier=2):
    if not isinstance(principal, Principal):
        raise DomainError('Server-verified security principal required',403)
    if principal.tier < tier:
        raise DomainError('This operation requires '+('supervisor' if tier>=3 else 'operator')+' permission',403)
    return principal


def restore_verified_session_after_reset(token,principal):
    """Preserve just the already-authenticated supervisor session across a deliberate local reset."""
    require_role(principal,3)
    if not token or _hash(token)[:12]!=principal.session_id:
        raise DomainError('Unable to restore previous verified demo session',403)
    expires=(datetime.now(timezone.utc)+timedelta(hours=SESSION_HOURS)).isoformat()
    with open_db(_conn(),True) as db:
        db.execute('INSERT INTO demo_session(token_hash,user_id,role,created_at,expires_at) VALUES(?,?,?,?,?)',
                   (_hash(token),principal.user_id,principal.role,utc(),expires))
