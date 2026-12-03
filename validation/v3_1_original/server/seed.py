"""Deliberately fictional pumping scheme and curated demo documents.
All records are scenario data, never a claim about a real pumping site.
"""
from .common import APPDB, EXTDB, open_db, utc, canon

ASSETS=[
 ('P1','Pump 1','PUMP','AQUA-150','Tank A feed',22.0,'ACTIVE',12.0),
 ('P2','Pump 2','PUMP','AQUA-200','Tank A feed',30.0,'FAULT',16.0),
 ('P3','Pump 3','PUMP','NOVA-300','Tank B feed',28.0,'ACTIVE',15.0),
]
TANKS=[('TA','Tank A',100.0,35.0, 'P1,P2'),('TB','Tank B',80.0,42.0,'P3')]
VILLAGES=[('V1','Nirmalwadi','TA',180,8.0),('V2','Sahyadri Nagar','TA',220,10.0),('V3','Shivgaon','TB',150,7.0),('V4','Pragatiwadi','TB',170,8.0)]
PARTS=[('BR-6205','Bearing set 6205','AQUA-200',4),('BR-6307','Bearing set 6307','NOVA-300',2),('BR-6203','Bearing set 6203','AQUA-150',2),('SEAL-200','Pump seal kit 200','AQUA-200',3),('SEAL-300','Pump seal kit 300','NOVA-300',2),('MOUNT-200','Mounting kit','AQUA-200',1),('MOUNT-300','Mounting kit','NOVA-300',1),('FUSE-15','Protective fuse 15A','ALL',6),('CONTACT-45','Contactor 45A','AQUA-200',2),('CONTACT-30','Contactor 30A','NOVA-300',2),('COUP-200','Coupling 200','AQUA-200',1),('COUP-300','Coupling 300','NOVA-300',1),('LUBE-01','Approved lubricating fluid','ALL',10),('FILTER-10','Strainer filter','ALL',5)]
DOCS=[
 ('MAN-P02-4.2','Maintenance manual • AQUA-200','manual','P2','High vibration can be associated with mounting, misalignment, or bearing wear. A trained maintenance technician should inspect according to approved site safety procedures; symptoms alone do not establish the cause.','4.2'),
 ('MAN-P03-4.2','Maintenance manual • NOVA-300','manual','P3','Elevated vibration and temperature can have multiple causes, including alignment, bearing condition, and mounting. Isolate the cause through approved inspection; do not infer a part replacement solely from these readings.','4.2'),
 ('MAN-P01-3.1','Maintenance manual • AQUA-150','manual','P1','Unexpected trips require checking event history and escalating to the authorized maintenance technician. Do not bypass electrical interlocks.','3.1'),
 ('WO-184','Prior incident • Pump 3','ticket','P3','Similar vibration and warmth were investigated previously; technician recorded loose mounting, not bearing failure. This historical incident is not a diagnosis of the present fault.','incident'),
 ('WO-109','Prior incident • Pump 2','ticket','P2','A previous Pump 2 incident involved bearing replacement after physical inspection. A new vibration complaint still requires confirmation before parts are consumed.','incident'),
 ('SENSOR-P02','Sensor snapshot • Pump 2','sensor','P2','Simulated observation at 14:02: vibration elevated; no calibrated machine-fault probability is available.','14:02'),
 ('WO-037','Distractor ticket • Pump 1','ticket','ALL','Older Pump 1 seal replacement followed a leaking flange, unrelated to the Pump 3 vibration incident; do not use it as evidence of a Pump 3 bearing fault.','archived'),
 ('SENSOR-P03','Sensor snapshot • Pump 3','sensor','P3','Simulated observation at 14:08: motor temperature elevated; vibration reported, cause unknown.','14:08'),
 ('POL-01','Site operating policy','policy','ALL','An operator may approve a single spare reservation after verified asset-and-part read-back. Work orders and dispatch need supervisor authorization. The AI does not actuate pumps or issue physical switching commands.','operations'),
 ('POL-02','Reservation correction policy','policy','ALL','Corrected asset facts invalidate related approvals. Verify whether a previously reserved component still fits; release safely if no longer justified, or escalate if an irreversible dependency exists.','recovery'),
 ('POL-03','Uncertain backend outcomes','policy','ALL','On timeout or connection loss do not assume success or failure. Reconcile using the original idempotency key. Never blindly retry if backend result cannot be authoritatively determined.','reconciliation'),
 ('SCHEME-01','Scheme dependency register','asset','ALL','Pump 1 and Pump 2 are connected to Tank A; Pump 3 is connected to Tank B. Tank A feeds Nirmalwadi and Sahyadri Nagar; Tank B feeds Shivgaon and Pragatiwadi.','connectivity'),
 ('SPARE-01','Parts compatibility catalogue','parts','ALL','AQUA-200 uses BR-6205; NOVA-300 uses BR-6307. A spare for one model must never be assumed compatible with another without a match in the registered part catalogue.','compatibility'),
]

def init_app_db(reset=False):
    if reset:
        for path in (APPDB,):
            for f in (path,):
                if f.exists(): f.unlink()
    with open_db(APPDB, True) as db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS asset(id TEXT PRIMARY KEY,name TEXT,kind TEXT,model TEXT,feed TEXT,kw REAL,status TEXT,flow_klh REAL,sim INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS tank(id TEXT PRIMARY KEY,name TEXT,capacity_kl REAL,level_kl REAL,pump_ids TEXT,sim INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS village(id TEXT PRIMARY KEY,name TEXT,tank_id TEXT,households INTEGER,demand_klh REAL,sim INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS part(id TEXT PRIMARY KEY,name TEXT,model TEXT,sim INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS knowledge(id TEXT PRIMARY KEY,title TEXT,kind TEXT,asset_id TEXT,content TEXT,section TEXT,sim INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS incident(id TEXT PRIMARY KEY,version INTEGER NOT NULL,asset_id TEXT,symptoms TEXT,status TEXT,created_at TEXT,updated_at TEXT,sim INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS incident_version(incident_id TEXT,version INTEGER,asset_id TEXT,symptoms TEXT,reason TEXT,created_at TEXT,PRIMARY KEY(incident_id,version));
        CREATE TABLE IF NOT EXISTS operation(id TEXT PRIMARY KEY,incident_id TEXT,version INTEGER,kind TEXT,target TEXT,payload TEXT,payload_hash TEXT,op_key TEXT UNIQUE,epoch INTEGER,part_id TEXT,qty INTEGER,tier INTEGER,state TEXT,approval_id TEXT,readback_ack INTEGER DEFAULT 0,readback_text TEXT,external_ref TEXT,stale INTEGER DEFAULT 0,needs_reconcile INTEGER DEFAULT 0,created_at TEXT,updated_at TEXT,sim INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS approval(id TEXT PRIMARY KEY,operation_id TEXT,version INTEGER,person_role TEXT,method TEXT,confirmed_text TEXT,created_at TEXT);
        CREATE TABLE IF NOT EXISTS premise(operation_id TEXT,kind TEXT,ref TEXT,value TEXT,PRIMARY KEY(operation_id,kind,ref));
        CREATE TABLE IF NOT EXISTS dependency(parent_op TEXT,child_op TEXT,kind TEXT,PRIMARY KEY(parent_op,child_op));
        CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY AUTOINCREMENT,at TEXT,incident_id TEXT,op_id TEXT,kind TEXT,payload TEXT,prev_hash TEXT,hash TEXT);
        CREATE TABLE IF NOT EXISTS metric(id INTEGER PRIMARY KEY AUTOINCREMENT,at TEXT,kind TEXT,value REAL,meta TEXT);
        CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY AUTOINCREMENT,at TEXT,incident_id TEXT,role TEXT,notes TEXT);
        CREATE TABLE IF NOT EXISTS reasoning_snapshot(id TEXT PRIMARY KEY,incident_id TEXT NOT NULL,version INTEGER NOT NULL,
         evidence_hash TEXT NOT NULL,mode TEXT NOT NULL,recommendation TEXT,created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS readback_challenge(
          entity_type TEXT NOT NULL,entity_id TEXT NOT NULL,token_hash TEXT NOT NULL,
          session_id TEXT NOT NULL,expires_at TEXT NOT NULL,acknowledged INTEGER NOT NULL DEFAULT 0,
          consumed INTEGER NOT NULL DEFAULT 0,created_at TEXT NOT NULL,
          PRIMARY KEY(entity_type,entity_id));
        CREATE TABLE IF NOT EXISTS demo_session(token_hash TEXT PRIMARY KEY,user_id TEXT NOT NULL,role TEXT NOT NULL,created_at TEXT NOT NULL,expires_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS correction(id TEXT PRIMARY KEY,incident_id TEXT NOT NULL,base_version INTEGER NOT NULL,
          original_asset TEXT NOT NULL,proposed_asset TEXT NOT NULL,requester TEXT NOT NULL,requested_role TEXT NOT NULL,confirmed_by_role TEXT,
          reason TEXT,state TEXT NOT NULL,hold_active INTEGER NOT NULL DEFAULT 1,readback_text TEXT,readback_ack INTEGER NOT NULL DEFAULT 0,
          readback_session TEXT,expires_at TEXT NOT NULL,created_at TEXT NOT NULL,confirmed_at TEXT,updated_at TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS correction_hold_idx ON correction(incident_id,hold_active);
        ''')
        for a in ASSETS: db.execute('INSERT OR IGNORE INTO asset(id,name,kind,model,feed,kw,status,flow_klh) VALUES(?,?,?,?,?,?,?,?)',a)
        for t in TANKS: db.execute('INSERT OR IGNORE INTO tank(id,name,capacity_kl,level_kl,pump_ids) VALUES(?,?,?,?,?)',t)
        for v in VILLAGES: db.execute('INSERT OR IGNORE INTO village(id,name,tank_id,households,demand_klh) VALUES(?,?,?,?,?)',v)
        for p in PARTS: db.execute('INSERT OR IGNORE INTO part(id,name,model) VALUES(?,?,?)',p[:3])
        for d in DOCS: db.execute('INSERT OR IGNORE INTO knowledge(id,title,kind,asset_id,content,section) VALUES(?,?,?,?,?,?)',d)

def init_inventory_db(reset=False):
    if reset and EXTDB.exists(): EXTDB.unlink()
    with open_db(EXTDB, True) as db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS stock(part_id TEXT PRIMARY KEY,on_hand INTEGER NOT NULL,sim INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS reservation(id TEXT PRIMARY KEY,op_key TEXT UNIQUE NOT NULL,incident_id TEXT,part_id TEXT,qty INTEGER NOT NULL,state TEXT NOT NULL,payload_hash TEXT,created_at TEXT,updated_at TEXT);
        CREATE UNIQUE INDEX IF NOT EXISTS one_live_part ON reservation(incident_id,part_id) WHERE state='ACTIVE';
        CREATE TABLE IF NOT EXISTS workorder(id TEXT PRIMARY KEY,op_key TEXT UNIQUE NOT NULL,incident_id TEXT,asset_id TEXT,description TEXT,state TEXT,created_at TEXT);
        CREATE TABLE IF NOT EXISTS notification(id TEXT PRIMARY KEY,op_key TEXT UNIQUE NOT NULL,incident_id TEXT,text TEXT,created_at TEXT);
        ''')
        for p in PARTS: db.execute('INSERT OR IGNORE INTO stock(part_id,on_hand) VALUES(?,?)',(p[0],p[3]))
