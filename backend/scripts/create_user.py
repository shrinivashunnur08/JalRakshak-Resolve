"""Trusted local-only bootstrap tool. Never expose through an HTTP endpoint."""
import argparse
import getpass
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app.db import init_db
from app.auth import make_user,ROLE_PERMISSIONS

def main():
    parser=argparse.ArgumentParser(description='Create trusted local demo account')
    parser.add_argument('--username',required=True)
    parser.add_argument('--role',required=True,choices=list(ROLE_PERMISSIONS))
    args=parser.parse_args()
    a=getpass.getpass('New password (12–128 characters, hidden): ')
    b=getpass.getpass('Confirm password: ')
    if a!=b:
        print('ERROR: Passwords do not match');return 1
    init_db()
    try:
        row=make_user(args.username,a,args.role)
    except Exception as exc:
        print('ERROR:',type(exc).__name__,str(exc));return 1
    print('ACCOUNT CREATED:',row['username'],'role:',row['role'])
    return 0
if __name__=='__main__':raise SystemExit(main())
