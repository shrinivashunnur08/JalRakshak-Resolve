"""SQLite persistence and additive migrations for JalRakshak Resolve.

No startup routine deletes a user's existing database. Seed rows are fictional.
"""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
SEED_ASSETS = [
    ('P-01', 'North Works', 'Tank A', 'AQUA-200', 'BR-6205'),
    ('P-02', 'North Works', 'Tank A', 'AQUA-200', 'BR-6205'),
    ('P-03', 'East Works', 'Tank B', 'NOVA-300', 'BR-6307'),
    ('P-04', 'East Works', 'Tank B', 'NOVA-300', 'BR-6307'),
]


def database_file():
    return Path(os.getenv('JR_DATABASE_PATH') or BASE / 'data' / 'jalrakshak.db')


@contextmanager
def connection():
    path = database_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(path), timeout=20, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA busy_timeout=20000')
    try:
        yield db
    finally:
        db.close()


@contextmanager
def atomic(db):
    """Serialize writers; rollback every partial operation on an exception."""
    db.execute('BEGIN IMMEDIATE')
    try:
        yield
        db.commit()
    except BaseException:
        db.rollback()
        raise


def _columns(db, table):
    return {row['name'] for row in db.execute(f'PRAGMA table_info("{table}")')}


def init_db():
    with connection() as db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS assets (
          id TEXT PRIMARY KEY, site TEXT NOT NULL, tank TEXT NOT NULL,
          model TEXT NOT NULL, bearing TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS incidents (
          id TEXT PRIMARY KEY, asset_id TEXT NOT NULL REFERENCES assets(id),
          description TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'REPORTED',
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS incident_events (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          incident_id TEXT NOT NULL REFERENCES incidents(id),
          event_type TEXT NOT NULL, description TEXT NOT NULL,
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS users (
          id TEXT PRIMARY KEY, username TEXT NOT NULL UNIQUE,
          password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(
          role IN ('admin','supervisor','operator','technician')),
          active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
          token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id),
          csrf_token TEXT NOT NULL, expires_at TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS login_attempts (
          username TEXT PRIMARY KEY, failures INTEGER NOT NULL DEFAULT 0,
          locked_until TEXT
        );
        CREATE TABLE IF NOT EXISTS audit_events (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          actor_id TEXT REFERENCES users(id), action TEXT NOT NULL,
          target_type TEXT NOT NULL, target_id TEXT, created_at TEXT NOT NULL,
          detail TEXT NOT NULL DEFAULT '{}'
        );
        CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
        CREATE INDEX IF NOT EXISTS idx_audit_time ON audit_events(id);
        CREATE TABLE IF NOT EXISTS inventory_stock (
          part_no TEXT PRIMARY KEY, total INTEGER NOT NULL CHECK(total >= 0),
          label TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS reservations (
          id TEXT PRIMARY KEY, incident_id TEXT NOT NULL REFERENCES incidents(id),
          asset_id TEXT NOT NULL REFERENCES assets(id), part_no TEXT NOT NULL,
          state TEXT NOT NULL CHECK(state IN ('ACTIVE','RELEASED')),
          created_at TEXT NOT NULL, released_at TEXT,
          approval_id TEXT NOT NULL
        );
        CREATE UNIQUE INDEX IF NOT EXISTS one_live_incident_reservation
          ON reservations(incident_id) WHERE state='ACTIVE';
        CREATE TABLE IF NOT EXISTS proposals (
          id TEXT PRIMARY KEY, incident_id TEXT NOT NULL REFERENCES incidents(id),
          base_version INTEGER NOT NULL, asset_id TEXT NOT NULL,
          part_no TEXT NOT NULL, note TEXT NOT NULL,
          state TEXT NOT NULL CHECK(state IN ('PROPOSED','APPROVED','STALE')),
          created_by TEXT REFERENCES users(id), created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS approvals (
          id TEXT PRIMARY KEY, proposal_id TEXT NOT NULL REFERENCES proposals(id),
          incident_id TEXT NOT NULL REFERENCES incidents(id),
          approved_by TEXT NOT NULL REFERENCES users(id),
          base_version INTEGER NOT NULL, payload_hash TEXT NOT NULL,
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS operations (
          id TEXT PRIMARY KEY, incident_id TEXT NOT NULL REFERENCES incidents(id),
          action TEXT NOT NULL, outcome TEXT NOT NULL CHECK(outcome IN
          ('CANCELLED','UNCONFIRMED','COMMITTED','COMPENSATED','ESCALATED')),
          target TEXT NOT NULL, idem_key TEXT NOT NULL UNIQUE,
          incident_version INTEGER NOT NULL, detail TEXT NOT NULL,
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS work_orders (
          id TEXT PRIMARY KEY, incident_id TEXT NOT NULL REFERENCES incidents(id),
          assigned_to TEXT REFERENCES users(id), status TEXT NOT NULL,
          checklist TEXT NOT NULL, completion_note TEXT,
          verified_by TEXT REFERENCES users(id), created_at TEXT NOT NULL,
          updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS knowledge (
          id TEXT PRIMARY KEY, title TEXT NOT NULL, asset_model TEXT NOT NULL,
          content TEXT NOT NULL, provenance TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sensor_readings (
          id INTEGER PRIMARY KEY AUTOINCREMENT, asset_id TEXT NOT NULL REFERENCES assets(id),
          measured_at TEXT NOT NULL, vibration_mm_s REAL NOT NULL CHECK(vibration_mm_s >= 0),
          temperature_c REAL NOT NULL, source TEXT NOT NULL,
          created_by TEXT REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS preventive_plans (
          id TEXT PRIMARY KEY, asset_id TEXT NOT NULL REFERENCES assets(id),
          cadence_days INTEGER NOT NULL CHECK(cadence_days BETWEEN 1 AND 365),
          next_due TEXT NOT NULL, checklist TEXT NOT NULL,
          assigned_to TEXT REFERENCES users(id), active INTEGER NOT NULL DEFAULT 1,
          created_by TEXT NOT NULL REFERENCES users(id), created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS preventive_visits (
          id TEXT PRIMARY KEY, plan_id TEXT NOT NULL REFERENCES preventive_plans(id),
          asset_id TEXT NOT NULL REFERENCES assets(id), due_date TEXT NOT NULL,
          status TEXT NOT NULL CHECK(status IN ('ISSUED','SUBMITTED','VERIFIED')),
          assigned_to TEXT REFERENCES users(id), evidence_note TEXT, handover_note TEXT,
          submitted_by TEXT REFERENCES users(id), verified_by TEXT REFERENCES users(id),
          created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
          UNIQUE(plan_id,due_date)
        );
        ''')
        # Safe migrations over already-existing Chunk 01/02 databases.
        if 'created_by' not in _columns(db, 'incidents'):
            db.execute('ALTER TABLE incidents ADD COLUMN created_by TEXT REFERENCES users(id)')
        if 'version' not in _columns(db, 'incidents'):
            db.execute('ALTER TABLE incidents ADD COLUMN version INTEGER NOT NULL DEFAULT 1')
        if 'detail' not in _columns(db, 'audit_events'):
            db.execute("ALTER TABLE audit_events ADD COLUMN detail TEXT NOT NULL DEFAULT '{}'")
        if 'submitted_by' not in _columns(db, 'work_orders'):
            db.execute('ALTER TABLE work_orders ADD COLUMN submitted_by TEXT REFERENCES users(id)')
        if 'asset_id' not in _columns(db, 'work_orders'):
            db.execute('ALTER TABLE work_orders ADD COLUMN asset_id TEXT REFERENCES assets(id)')
            # Do NOT backfill from present incident.asset_id; corrected cases could
            # otherwise misattribute historical work to a different pump.

        db.executemany('INSERT OR IGNORE INTO assets (id,site,tank,model,bearing) VALUES(?,?,?,?,?)', SEED_ASSETS)
        db.executemany('INSERT OR IGNORE INTO inventory_stock(part_no,total,label) VALUES (?,?,?)', [
            ('BR-6205', 2, 'Bearing, AQUA-200'),
            ('BR-6307', 2, 'Bearing, NOVA-300'),
        ])
        # Fictional snippets: not manufacturer-issued maintenance manuals.
        db.executemany('''INSERT OR IGNORE INTO knowledge(id,title,asset_model,content,provenance)
          VALUES(?,?,?,?,?)''', [
            ('SIM-KB-001', 'High vibration check', 'AQUA-200',
             'When elevated vibration is reported, inspect the bearing, alignment and mounting. Isolate before inspection under site procedure. Do not infer failure from vibration alone.', 'SIMULATED - demonstration note, not manufacturer guidance'),
            ('SIM-KB-002', 'Repeated motor trips', 'AQUA-200',
             'Record electrical trip codes and load history. Check protective-device and supply conditions with qualified staff. Do not remotely reset a motor solely from a model suggestion.', 'SIMULATED - demonstration note, not manufacturer guidance'),
            ('SIM-KB-003', 'Vibration and bearing check', 'NOVA-300',
             'Investigate abnormal vibration, shaft alignment, mounting and bearing condition; confirm locally under lockout procedures before any work.', 'SIMULATED - demonstration note, not manufacturer guidance'),
            ('SIM-KB-004', 'Asset identity read-back', 'ALL',
             'Before any part reservation confirm asset ID, site and supply group; a correction invalidates previously approved proposals and requires fresh approval.', 'SIMULATED - demonstration policy'),
        ])
