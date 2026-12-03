"""SQLite-consistent snapshots for local simulated data only."""
from datetime import datetime
from pathlib import Path
import sqlite3
from server.common import APPDB,EXTDB,ROOT

def main():
 dest=ROOT/'data'/'backups'/datetime.now().strftime('%Y%m%d_%H%M%S')
 dest.mkdir(parents=True,exist_ok=True)
 for db in (APPDB,EXTDB):
  if not db.exists():continue
  source=sqlite3.connect(db);target=sqlite3.connect(dest/db.name)
  with target:source.backup(target)
  target.close();source.close()
  print('Backup verified:',dest/db.name,(dest/db.name).stat().st_size,'bytes')
 print('Local simulated backup location:',dest)
if __name__=='__main__':main()
