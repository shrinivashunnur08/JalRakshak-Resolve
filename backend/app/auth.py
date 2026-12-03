"""Argon2 authentication, server-side sessions and role/CSRF enforcement."""
import hashlib
import json
import os
import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import Depends, HTTPException, Request

from .db import atomic, connection

COOKIE_NAME = 'jr_session'
SESSION_SECONDS = 8 * 60 * 60
HASHER = PasswordHasher()
ROLE_PERMISSIONS = {
    'admin': ['assets:read','incident:read','incident:create','incident:correct',
              'proposal:create','proposal:approve','workorder:manage','workorder:verify','maintenance:read','maintenance:plan','maintenance:verify',
              'evidence:read','evidence:upload','sensor:read','sensor:write','audit:read','users:read','users:create','users:manage'],
    'supervisor': ['assets:read','incident:read','incident:create','incident:correct',
                   'proposal:create','proposal:approve','workorder:manage','workorder:verify','maintenance:read','maintenance:plan','maintenance:verify',
                   'evidence:read','evidence:upload','sensor:read','sensor:write','audit:read'],
    'operator': ['assets:read','incident:read','incident:create','incident:correct',
                 'proposal:create','evidence:read','sensor:read','sensor:write','maintenance:read','maintenance:submit'],
    'technician': ['assets:read','incident:read','evidence:read','sensor:read','workorder:read','maintenance:read','maintenance:submit'],
}


def utc_iso():
    return datetime.now(timezone.utc).isoformat()


def token_hash(raw):
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def audit(db, actor_id, action, target_type, target_id=None, detail=None):
    db.execute('''INSERT INTO audit_events(actor_id,action,target_type,target_id,created_at,detail)
        VALUES(?,?,?,?,?,?)''', (actor_id, action, target_type, target_id, utc_iso(), json.dumps(detail or {})))


def make_user(username, password, role, actor_id=None):
    username = username.strip().lower()
    if not re.fullmatch(r'[a-z0-9_.-]{3,32}', username):
        raise ValueError('Username must be 3–32 alphanumeric/._- characters')
    if role not in ROLE_PERMISSIONS:
        raise ValueError('Unknown role')
    if not 12 <= len(password) <= 128:
        raise ValueError('Password must have 12–128 characters')
    uid, created = str(uuid4()), utc_iso()
    with connection() as db, atomic(db):
        db.execute('''INSERT INTO users(id,username,password_hash,role,active,created_at)
          VALUES(?,?,?,?,1,?)''', (uid, username, HASHER.hash(password), role, created))
        audit(db, actor_id, 'USER_CREATED', 'user', uid, {'role': role})
    return {'id': uid,'username': username,'role': role,'active': True,'created_at': created}


def public_user(row):
    return {'id': row['id'],'username': row['username'],'role': row['role'],
            'active': bool(row['active']), 'permissions': ROLE_PERMISSIONS.get(row['role'], [])}


def verify_password(hashed, raw):
    try:
        return HASHER.verify(hashed, raw)
    except (VerificationError, InvalidHashError, ValueError, TypeError):
        return False


def verify_browser_origin(request):
    origin = request.headers.get('origin')
    allowed = {'http://127.0.0.1:5173','http://localhost:5173',
               'http://127.0.0.1:8000','http://localhost:8000'}
    configured = os.getenv('JR_ALLOWED_ORIGIN', '').strip()
    if configured:
        allowed.add(configured)
    if origin and origin not in allowed:
        raise HTTPException(403, 'Untrusted browser origin')


def _session_row(request):
    raw = request.cookies.get(COOKIE_NAME)
    if not raw:
        return None
    with connection() as db:
        return db.execute('''SELECT u.*,s.csrf_token,s.token_hash,s.expires_at FROM sessions s
          JOIN users u ON u.id=s.user_id WHERE s.token_hash=? AND u.active=1 AND s.expires_at>?''',
          (token_hash(raw), utc_iso())).fetchone()


def optional_user(request: Request):
    return _session_row(request)


def require_user(request: Request):
    user = _session_row(request)
    if user is None:
        raise HTTPException(401, 'Please sign in')
    return user


def require_permission(permission):
    def check(user=Depends(require_user)):
        if permission not in ROLE_PERMISSIONS.get(user['role'], []):
            raise HTTPException(403, 'Your role does not permit this operation')
        return user
    return check


def require_write(request: Request, user=Depends(require_user)):
    verify_browser_origin(request)
    csrf = request.headers.get('x-csrf-token','')
    if not csrf or not secrets.compare_digest(csrf, user['csrf_token']):
        raise HTTPException(403, 'Missing or invalid CSRF token')
    return user


def require_write_permission(permission):
    def check(user=Depends(require_write)):
        if permission not in ROLE_PERMISSIONS.get(user['role'], []):
            raise HTTPException(403, 'Your role does not permit this operation')
        return user
    return check


def is_locked(username):
    with connection() as db:
        row = db.execute('SELECT locked_until FROM login_attempts WHERE username=?', (username,)).fetchone()
    return bool(row and row['locked_until'] and row['locked_until'] > utc_iso())


def record_failed_login(username):
    with connection() as db, atomic(db):
        row = db.execute('SELECT failures,locked_until FROM login_attempts WHERE username=?',(username,)).fetchone()
        if row and row['locked_until'] and row['locked_until'] <= utc_iso():
            failures = 1
        else:
            failures = (row['failures'] if row else 0) + 1
        locked_until = (datetime.now(timezone.utc)+timedelta(minutes=5)).isoformat() if failures >=5 else None
        db.execute('''INSERT INTO login_attempts(username,failures,locked_until) VALUES(?,?,?)
            ON CONFLICT(username) DO UPDATE SET failures=excluded.failures, locked_until=excluded.locked_until''',
            (username,failures,locked_until))
        audit(db,None,'LOGIN_FAILED','username',username)


def clear_failed_login(username):
    with connection() as db:
        db.execute('DELETE FROM login_attempts WHERE username=?',(username,))


def create_session(user_id):
    raw = secrets.token_urlsafe(32)
    csrf = secrets.token_urlsafe(32)
    created = datetime.now(timezone.utc)
    with connection() as db, atomic(db):
        db.execute('''INSERT INTO sessions(token_hash,user_id,csrf_token,expires_at,created_at)
           VALUES(?,?,?,?,?)''', (token_hash(raw),user_id,csrf,
           (created+timedelta(seconds=SESSION_SECONDS)).isoformat(),created.isoformat()))
        audit(db,user_id,'LOGIN_SUCCESS','session')
    return raw,csrf
