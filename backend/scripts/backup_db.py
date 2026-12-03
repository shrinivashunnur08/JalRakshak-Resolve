"""SQLite online backup; source is never deleted or overwritten."""
import argparse
import sqlite3
import sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.db import database_file

def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--out-dir',default=str(ROOT/'backups'))
 args=parser.parse_args()
 src=database_file()
 if not src.exists():
  print('No database exists at',src);return 1
 directory=Path(args.out_dir);directory.mkdir(parents=True,exist_ok=True)
 destination=directory/('jalrakshak-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.db')
 with sqlite3.connect(src) as source, sqlite3.connect(destination) as backup:
  source.backup(backup)
  assert backup.execute('PRAGMA quick_check').fetchone()[0]=='ok'
 print('BACKUP VERIFIED:',destination)
 print('Keep it private. It may contain user hashes and operational records.')
 return 0
if __name__=='__main__':raise SystemExit(main())
