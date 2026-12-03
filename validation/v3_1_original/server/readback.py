"""Single-use local confirmation challenge bound to a specific authenticated session.
A typed nonce is evidence of active user interaction, NOT proof the human heard audio.
The server can only attest uninterrupted Live-turn completion if it receives trusted
relay events; browser acknowledgements remain explicitly human-asserted demo steps.
"""
import hashlib
import hmac
import secrets
from datetime import datetime,timedelta,timezone
from .auth import require_role
from .common import DomainError,utc

TTL_SECONDS=180

def _hash(code):
    return hashlib.sha256(code.encode('utf-8')).hexdigest()

def mint(db,kind,entity_id,principal):
    require_role(principal,2)
    # Eight hex chars are readable and randomly generated; never record raw code in audit.
    code=secrets.token_hex(4).upper()
    expires=(datetime.now(timezone.utc)+timedelta(seconds=TTL_SECONDS)).isoformat()
    db.execute("""INSERT INTO readback_challenge(entity_type,entity_id,token_hash,session_id,expires_at,acknowledged,consumed,created_at)
       VALUES(?,?,?,?,?,0,0,?) ON CONFLICT(entity_type,entity_id) DO UPDATE SET
       token_hash=excluded.token_hash,session_id=excluded.session_id,expires_at=excluded.expires_at,
       acknowledged=0,consumed=0,created_at=excluded.created_at""",
       (kind,entity_id,_hash(code),principal.session_id,expires,utc()))
    return code

def _check(db,kind,entity_id,principal):
    require_role(principal,2)
    row=db.execute('SELECT * FROM readback_challenge WHERE entity_type=? AND entity_id=?',(kind,entity_id)).fetchone()
    if not row or row['session_id']!=principal.session_id:
        raise DomainError('A read-back must be issued in this authenticated session',403)
    if row['consumed'] or row['expires_at']<=utc():
        raise DomainError('Read-back challenge expired or consumed; issue a new read-back',409)
    return row

def acknowledge(db,kind,entity_id,principal,code,interrupted=False):
    row=_check(db,kind,entity_id,principal)
    if interrupted:
        db.execute('UPDATE readback_challenge SET acknowledged=0 WHERE entity_type=? AND entity_id=?',(kind,entity_id))
        return False
    if not code or not hmac.compare_digest(_hash(code.strip().upper()),row['token_hash']):
        raise DomainError('Read-back verification code incorrect; check the displayed code',422)
    db.execute('UPDATE readback_challenge SET acknowledged=1 WHERE entity_type=? AND entity_id=?',(kind,entity_id))
    return True

def assert_confirmation(db,kind,entity_id,principal,confirmation):
    row=_check(db,kind,entity_id,principal)
    if not row['acknowledged']:
        raise DomainError('Uninterrupted read-back and challenge acknowledgement required',409)
    # The confirmation string must carry the exact unique correction/operation ID and code.
    parts=confirmation.strip().upper().split()
    if len(parts)!=3 or parts[:2]!=['CONFIRM',entity_id.upper()] or not hmac.compare_digest(_hash(parts[2]),row['token_hash']):
        raise DomainError('Type CONFIRM '+entity_id+' <READBACK-CODE> exactly; ambiguous speech is not authorization',422)

def consume(db,kind,entity_id):
    db.execute('UPDATE readback_challenge SET consumed=1,acknowledged=0 WHERE entity_type=? AND entity_id=?',(kind,entity_id))

def invalidate_session(db,session_id):
    db.execute('UPDATE readback_challenge SET acknowledged=0 WHERE session_id=? AND consumed=0',(session_id,))
