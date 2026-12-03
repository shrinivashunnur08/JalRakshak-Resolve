"""Shared random secret between the two LOCAL mock services.
Makes public browser/API requests unable to bypass the primary gateway via port 8011.
This is not a production service-to-service identity solution.
"""
import hmac
import os
import secrets
from .common import DBDIR

KEY_FILE = DBDIR / '.inventory_service_token'

def service_token():
    try:
        return KEY_FILE.read_text(encoding='utf-8').strip()
    except FileNotFoundError:
        token = secrets.token_urlsafe(48)
        try:
            fd = os.open(str(KEY_FILE), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write(token)
            return token
        except FileExistsError:
            return KEY_FILE.read_text(encoding='utf-8').strip()

def allowed(candidate):
    return bool(candidate and hmac.compare_digest(service_token(), candidate))
