"""Trusted local-only recovery. Revokes sessions; clears account lockouts."""
import argparse
import getpass
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app.db import connection,atomic,init_db
from app.auth import HASHER,audit

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--username',required=True)
    username=parser.parse_args().username.strip().lower()
    init_db()
    with connection() as db:
        row=db.execute('SELECT id FROM users WHERE username=? AND active=1',(username,)).fetchone()
    if not row:
        print('Active user not found');return 1
    secret=getpass.getpass('New password: ')
    confirm=getpass.getpass('Confirm new password: ')
    if secret!=confirm or not 12<=len(secret)<=128:
        print('Password mismatch or invalid length');return 1
    with connection() as db,atomic(db):
        db.execute('UPDATE users SET password_hash=? WHERE id=?',(HASHER.hash(secret),row['id']))
        db.execute('DELETE FROM sessions WHERE user_id=?',(row['id'],))
        db.execute('DELETE FROM login_attempts WHERE username=?',(username,))
        audit(db,row['id'],'PASSWORD_RESET_LOCAL','user',row['id'])
    print('PASSWORD RESET SUCCESSFUL for',username,'; old sessions revoked')
    return 0
if __name__=='__main__':raise SystemExit(main())
