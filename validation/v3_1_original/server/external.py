"""Independent simulated inventory + work-order service. Run on port 8011.
The inventory DB is the SOLE authoritative stock ledger. The main app cannot edit it.
"""
import time
import uuid
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from .common import EXTDB, open_db, utc, canon, digest, rows
from .seed import init_inventory_db
from .internal_auth import allowed

app=FastAPI(title='JalRakshak Mock Operations Service', version='2.0')

@app.middleware('http')
async def internal_gateway(request: Request, call_next):
    if request.url.path != '/health' and not allowed(request.headers.get('X-JR-Internal-Key')):
        from fastapi.responses import JSONResponse
        return JSONResponse(status_code=403,content={'detail':'Only the authenticated local gateway may use the mock ledger'})
    return await call_next(request)


class Reserve(BaseModel):
    key:str; incident_id:str; part_id:str; qty:int=Field(ge=1,le=100); payload_hash:str
    delay_ms:int=Field(default=0, ge=0,le=10000)
    drop_after_commit:bool=False
class Release(BaseModel):
    key:str; original_key:str; delay_ms:int=Field(default=0, ge=0,le=10000); drop_after_commit:bool=False
class Workorder(BaseModel):
    key:str; incident_id:str; asset_id:str; description:str; payload_hash:str
    delay_ms:int=Field(default=0, ge=0,le=10000); drop_after_commit:bool=False
class Dispatch(BaseModel):
    key:str; incident_id:str; text:str; payload_hash:str

@app.on_event('startup')
def start(): init_inventory_db()

def register(key,kind,ph):
    """Atomically add PENDING request before any deliberate delay."""
    with open_db(EXTDB,True) as db:
        old=db.execute('SELECT * FROM request_log WHERE key=?',(key,)).fetchone()
        if old:
            if old['payload_hash']!=ph or old['kind']!=kind:
                raise HTTPException(409,'Idempotency key reused with different payload')
            return dict(old)
        db.execute('INSERT INTO request_log(key,kind,payload_hash,state,created_at) VALUES(?,?,?,?,?)',(key,kind,ph,'PENDING',utc()))
    return None

def ensure_request_table():
    with open_db(EXTDB,True) as db:
        db.execute('CREATE TABLE IF NOT EXISTS request_log(key TEXT PRIMARY KEY,kind TEXT,payload_hash TEXT,state TEXT,created_at TEXT,completed_at TEXT,external_ref TEXT)')

@app.on_event('startup')
def start_journal(): ensure_request_table()

def existing(key):
    with open_db(EXTDB) as db:
        q=db.execute('SELECT * FROM request_log WHERE key=?',(key,)).fetchone()
        return dict(q) if q else None

def finish(db,key,state,ref=None):
    db.execute('UPDATE request_log SET state=?,external_ref=?,completed_at=? WHERE key=?',(state,ref,utc(),key))

def maybe_drop(flag):
    if flag: raise HTTPException(503,'Simulated response dropped AFTER server commit; query by original key')

@app.get('/health')
def health():return {'status':'ok','simulated':True,'authority':'inventory service'}

@app.get('/state')
def state():
    with open_db(EXTDB) as db:
        return {'stock':rows(db.execute('SELECT * FROM stock ORDER BY part_id')),
         'reservations':rows(db.execute('SELECT * FROM reservation ORDER BY created_at DESC')),
         'workorders':rows(db.execute('SELECT * FROM workorder ORDER BY created_at DESC')),
         'notifications':rows(db.execute('SELECT * FROM notification ORDER BY created_at DESC')),
         'request_log':rows(db.execute('SELECT * FROM request_log ORDER BY created_at DESC')),
         'simulated':True}

@app.get('/lookup/{key}')
def lookup(key:str):
    q=existing(key)
    return {'key':key,'state':q['state'] if q else 'NOT_FOUND', 'external_ref':q['external_ref'] if q else None,
            'authoritative':True,'simulated':True}

@app.post('/reserve')
def reserve(p:Reserve):
    prior=register(p.key,'RESERVE',p.payload_hash)
    if prior:
        if prior['state']=='PENDING': return {'state':'PENDING','key':p.key}
        return {'state':prior['state'],'external_ref':prior['external_ref'],'idempotent_replay':True}
    if p.delay_ms: time.sleep(p.delay_ms/1000)
    try:
        with open_db(EXTDB,True) as db:
            stock=db.execute('SELECT on_hand FROM stock WHERE part_id=?',(p.part_id,)).fetchone()
            live=db.execute("SELECT id FROM reservation WHERE incident_id=? AND part_id=? AND state='ACTIVE'",(p.incident_id,p.part_id)).fetchone()
            reserved=db.execute("SELECT COALESCE(SUM(qty),0) AS n FROM reservation WHERE part_id=? AND state='ACTIVE'",(p.part_id,)).fetchone()['n']
            if live:
                finish(db,p.key,'REJECTED'); result={'state':'REJECTED','reason':'One live reservation per incident and part'}
            elif not stock or stock['on_hand']-reserved<p.qty:
                finish(db,p.key,'REJECTED'); result={'state':'REJECTED','reason':'Insufficient available stock'}
            else:
                ref='RES-'+uuid.uuid4().hex[:8].upper()
                db.execute('INSERT INTO reservation(id,op_key,incident_id,part_id,qty,state,payload_hash,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)',(ref,p.key,p.incident_id,p.part_id,p.qty,'ACTIVE',p.payload_hash,utc(),utc()))
                finish(db,p.key,'COMMITTED',ref)
                result={'state':'COMMITTED','external_ref':ref}
    except Exception:
        with open_db(EXTDB,True) as db: finish(db,p.key,'REJECTED')
        raise
    maybe_drop(p.drop_after_commit)
    return result

@app.post('/release')
def release(p:Release):
    ph=digest({'original_key':p.original_key})
    prior=register(p.key,'RELEASE',ph)
    if prior:
        return {'state':prior['state'],'external_ref':prior['external_ref'],'idempotent_replay':True}
    if p.delay_ms: time.sleep(p.delay_ms/1000)
    with open_db(EXTDB,True) as db:
        r=db.execute('SELECT * FROM reservation WHERE op_key=?',(p.original_key,)).fetchone()
        if r and r['state']=='ACTIVE':
            db.execute("UPDATE reservation SET state='RELEASED',updated_at=? WHERE op_key=?",(utc(),p.original_key))
            finish(db,p.key,'COMMITTED',r['id'])
            result={'state':'COMMITTED','external_ref':r['id']}
        elif r and r['state']=='RELEASED':
            finish(db,p.key,'COMMITTED',r['id']);result={'state':'COMMITTED','external_ref':r['id']}
        else:
            finish(db,p.key,'REJECTED');result={'state':'REJECTED','reason':'Original reservation not found'}
    maybe_drop(p.drop_after_commit)
    return result

@app.post('/workorders')
def workorders(p:Workorder):
    prior=register(p.key,'WORKORDER',p.payload_hash)
    if prior:return {'state':prior['state'],'external_ref':prior['external_ref'],'idempotent_replay':True}
    if p.delay_ms:time.sleep(p.delay_ms/1000)
    with open_db(EXTDB,True) as db:
        ref='WO-'+uuid.uuid4().hex[:8].upper()
        db.execute('INSERT INTO workorder(id,op_key,incident_id,asset_id,description,state,created_at) VALUES(?,?,?,?,?,?,?)',(ref,p.key,p.incident_id,p.asset_id,p.description,'DRAFT',utc()))
        finish(db,p.key,'COMMITTED',ref)
    maybe_drop(p.drop_after_commit)
    return {'state':'COMMITTED','external_ref':ref}

@app.post('/workorders/cancel')
def cancel_workorder(p:Release):
    ph=digest({'original_key':p.original_key})
    prior=register(p.key,'CANCEL_WORKORDER',ph)
    if prior:return {'state':prior['state'],'external_ref':prior['external_ref']}
    with open_db(EXTDB,True) as db:
        r=db.execute('SELECT * FROM workorder WHERE op_key=?',(p.original_key,)).fetchone()
        if r and r['state'] in ('DRAFT','CANCELLED'):
            db.execute("UPDATE workorder SET state='CANCELLED' WHERE id=?",(r['id'],))
            finish(db,p.key,'COMMITTED',r['id']); return {'state':'COMMITTED','external_ref':r['id']}
        finish(db,p.key,'REJECTED');return {'state':'REJECTED','reason':'Work order already dispatched or missing'}

@app.post('/notify')
def notify(p:Dispatch):
    prior=register(p.key,'NOTIFY',p.payload_hash)
    if prior:return {'state':prior['state'],'external_ref':prior['external_ref']}
    with open_db(EXTDB,True) as db:
        ref='NTF-'+uuid.uuid4().hex[:8].upper()
        db.execute('INSERT INTO notification VALUES(?,?,?,?,?)',(ref,p.key,p.incident_id,p.text,utc()))
        finish(db,p.key,'COMMITTED',ref)
    return {'state':'COMMITTED','external_ref':ref}

@app.post('/reset')
def reset():
    # DEMONSTRATION ONLY; invoked locally.
    init_inventory_db(reset=True)
    ensure_request_table()
    return {'reset':True,'simulated':True}

@app.get('/reservation/{key}')
def reservation_by_key(key:str):
    with open_db(EXTDB) as db:
        r=db.execute('SELECT * FROM reservation WHERE op_key=?',(key,)).fetchone()
        return {'found':bool(r),'reservation':dict(r) if r else None,'authoritative':True}
