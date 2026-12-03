import json
import os
import sqlite3
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from contextlib import contextmanager

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[1] / '.env')
except ImportError:
    pass

ROOT = Path(__file__).resolve().parents[1]
DBDIR = Path(os.getenv('DB_DIR','./data'))
if not DBDIR.is_absolute(): DBDIR = ROOT / DBDIR
DBDIR.mkdir(parents=True, exist_ok=True)
APPDB = DBDIR / 'operations.sqlite3'
EXTDB = DBDIR / 'inventory.sqlite3'


def utc(): return datetime.now(timezone.utc).isoformat(timespec='milliseconds')
def canon(obj): return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
def digest(obj): return hashlib.sha256(canon(obj).encode('utf-8')).hexdigest()

def new_connection(path):
    db = sqlite3.connect(path, timeout=20, isolation_level=None, check_same_thread=False)
    db.row_factory=sqlite3.Row
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA busy_timeout=20000')
    return db

@contextmanager
def open_db(path, write=False):
    db=new_connection(path)
    try:
        if write: db.execute('BEGIN IMMEDIATE')
        yield db
        if write: db.commit()
    except BaseException:
        if write: db.rollback()
        raise
    finally: db.close()

def obj(row):
    if row is None: return None
    return dict(row)

def rows(rs):return [dict(r) for r in rs]

class DomainError(Exception):
    def __init__(self, detail, status_code=409):
        super().__init__(detail)
        self.detail=detail
        self.status_code=status_code
