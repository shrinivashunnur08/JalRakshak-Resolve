"""JalRakshak Resolve — locally executable operational APIs.

No unreviewed AI output can mutate asset, inventory or work-order state.
"""
import os
import sqlite3
from contextlib import asynccontextmanager
from typing import Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Request, Response, WebSocket, UploadFile, File, Form
from pydantic import BaseModel, ConfigDict, Field

from . import config as _local_config  # loads optional backend/.env before routes
from .auth import (COOKIE_NAME, SESSION_SECONDS, HASHER, ROLE_PERMISSIONS, audit,
    clear_failed_login,create_session,is_locked,make_user,optional_user,
    public_user,record_failed_login,require_permission,require_user,require_write,
    require_write_permission,token_hash,utc_iso,verify_browser_origin,verify_password)
from .db import atomic, connection, init_db
from .voice import serve_voice, live_credentials_ready
from .intelligence import evidence_search,gemini_available,gemini_critique,incident_evidence,local_triage,sensor_insights
from .intake import interpret as interpret_text
from .maintenance import overview as maintenance_overview, create_plan, issue_visit, submit_visit, verify_visit
from .multiagent import run_specialists
from .workflow import approve,correct,event,get_case,propose,work_order_create,work_order_complete,work_order_verify,simulate_unconfirmed,reconcile_simulation

class Strict(BaseModel):
    model_config=ConfigDict(extra='forbid')
class LoginRequest(Strict):
    username:str=Field(min_length=1,max_length=32)
    password:str=Field(min_length=1,max_length=128)
class IncidentCreate(Strict):
    asset_id:str=Field(min_length=1,max_length=30)
    description:str=Field(min_length=10,max_length=800)
class ProposalCreate(Strict):
    note:str=Field(min_length=10,max_length=600)
class ApprovalRequest(Strict):
    proposal_id:str
    expected_version:int=Field(ge=1)
    idempotency_key:str=Field(min_length=8,max_length=128)
class CorrectionRequest(Strict):
    new_asset_id:str
    expected_version:int=Field(ge=1)
class WorkOrderRequest(Strict):
    assigned_to:str|None=None
class CompletionRequest(Strict):
    evidence_note:str=Field(min_length=15,max_length=1000)
class UserCreate(Strict):
    username:str=Field(pattern=r'^[a-z0-9_.-]{3,32}$')
    password:str=Field(min_length=12,max_length=128)
    role:Literal['admin','supervisor','operator','technician']
class UserActive(Strict):
    active:bool
class PasswordChange(Strict):
    current_password:str
    new_password:str=Field(min_length=12,max_length=128)
class SensorCreate(Strict):
    asset_id:str
    measured_at:str=Field(min_length=10,max_length=45)
    vibration_mm_s:float=Field(ge=0,le=1000)
    temperature_c:float=Field(ge=-100,le=400)
    source:str=Field(min_length=3,max_length=80)
class GeminiRequest(Strict):
    consent_to_send:bool

@asynccontextmanager
async def lifespan(app):
    init_db()
    yield

app=FastAPI(title='JalRakshak Resolve — Field Dossier API',version='0.4.0',lifespan=lifespan)

class PreventivePlanRequest(Strict):
    asset_id:str
    cadence_days:int=Field(ge=1,le=365)
    next_due:str=Field(min_length=10,max_length=10)
    checklist:list[str]=Field(min_length=1,max_length=12)
    assigned_to:str|None=None

class PreventiveVisitSubmission(Strict):
    evidence_note:str=Field(min_length=20,max_length=1500)
    handover_note:str=Field(default='',max_length=600)

@app.get('/api/maintenance')
def maintenance_list(user=Depends(require_permission('maintenance:read'))):
    return maintenance_overview()

@app.post('/api/maintenance/plans',status_code=201)
def maintenance_create_plan(body:PreventivePlanRequest,user=Depends(require_write_permission('maintenance:plan'))):
    return create_plan(body.asset_id,body.cadence_days,body.next_due,body.checklist,body.assigned_to,user['id'])

@app.post('/api/maintenance/plans/{plan_id}/issue')
def maintenance_issue(plan_id:str,user=Depends(require_write_permission('maintenance:plan'))):
    return issue_visit(plan_id,user['id'])

@app.post('/api/maintenance/visits/{visit_id}/submit')
def maintenance_submit(visit_id:str,body:PreventiveVisitSubmission,user=Depends(require_write_permission('maintenance:submit'))):
    return submit_visit(visit_id,body.evidence_note,body.handover_note,user['id'])

@app.post('/api/maintenance/visits/{visit_id}/verify')
def maintenance_verify(visit_id:str,user=Depends(require_write_permission('maintenance:verify'))):
    return verify_visit(visit_id,user['id'])

class IntakeTextRequest(Strict):
    text: str = Field(min_length=1, max_length=1000)

@app.post('/api/intake/interpret')
def interpret_intake(body:IntakeTextRequest, user=Depends(require_write_permission('incident:read'))):
    """Read-only. Operator read-back required before any incident is changed."""
    try:
        return interpret_text(body.text)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

@app.get('/api/health')
def health():
    return {'status':'ok','mode':'local_demo','version':'0.4.0'}

@app.get('/api/config')
def config(user=Depends(require_user)):
    return {'demo':True, 'gemini_configured':gemini_available(),
            'live_voice_configured':live_credentials_ready(),
            'gemini_model':os.getenv('GEMINI_MODEL','gemini-2.5-flash'),
            'live_model':os.getenv('GEMINI_LIVE_MODEL','gemini-live-2.5-flash-native-audio'),
            'notice':'Model access must be verified using your own API key and account.'}

@app.get('/api/session')
def session(request:Request):
    user=optional_user(request)
    if not user:return {'authenticated':False}
    return {'authenticated':True,'user':public_user(user),'csrf_token':user['csrf_token']}

@app.post('/api/login')
def login(body:LoginRequest,request:Request,response:Response):
    verify_browser_origin(request)
    username=body.username.strip().lower()
    if is_locked(username):raise HTTPException(429,'Too many attempts; retry after 5 minutes')
    with connection() as db:
        row=db.execute('SELECT * FROM users WHERE username=? AND active=1',(username,)).fetchone()
    if not row or not verify_password(row['password_hash'],body.password):
        record_failed_login(username)
        raise HTTPException(401,'Invalid username or password')
    clear_failed_login(username)
    raw,csrf=create_session(row['id'])
    response.set_cookie(key=COOKIE_NAME,value=raw,httponly=True,
       secure=os.getenv('JR_COOKIE_SECURE','false').lower()=='true',
       samesite='strict',path='/api',max_age=SESSION_SECONDS)
    return {'authenticated':True,'user':public_user(row),'csrf_token':csrf}

@app.post('/api/logout')
def logout(request:Request,response:Response,user=Depends(require_write)):
    raw=request.cookies.get(COOKIE_NAME)
    with connection() as db,atomic(db):
        db.execute('DELETE FROM sessions WHERE token_hash=?',(token_hash(raw),))
        audit(db,user['id'],'LOGOUT','session')
    response.delete_cookie(COOKIE_NAME,path='/api',httponly=True,samesite='strict',
        secure=os.getenv('JR_COOKIE_SECURE','false').lower()=='true')
    return {'ok':True}

@app.post('/api/change-password')
def change_password(body:PasswordChange,request:Request,user=Depends(require_write)):
    if not verify_password(user['password_hash'],body.current_password):
        raise HTTPException(400,'Current password is incorrect')
    raw=request.cookies.get(COOKIE_NAME)
    with connection() as db,atomic(db):
        db.execute('UPDATE users SET password_hash=? WHERE id=?',(HASHER.hash(body.new_password),user['id']))
        db.execute('DELETE FROM sessions WHERE user_id=? AND token_hash<>?',(user['id'],token_hash(raw)))
        audit(db,user['id'],'PASSWORD_CHANGED','user',user['id'])
    return {'ok':True}

@app.get('/api/bootstrap')
def bootstrap(user=Depends(require_permission('assets:read'))):
    with connection() as db:
        assets=[dict(r) for r in db.execute('SELECT * FROM assets ORDER BY id')]
        incidents=[dict(r) for r in db.execute('SELECT * FROM incidents ORDER BY created_at DESC,id DESC')]
    return {'demo':True,'assets':assets,'incidents':incidents}

@app.get('/api/incidents/{incident_id}')
def incident_detail(incident_id:str,user=Depends(require_permission('incident:read'))):
    # Backward compatible with the existing Field Dossier detail shape.
    return get_case(incident_id)

@app.post('/api/incidents',status_code=201)
def create_incident(body:IncidentCreate,user=Depends(require_write_permission('incident:create'))):
    description=body.description.strip()
    if len(description)<10:raise HTTPException(422,'Description too short')
    inc_id='INC-'+uuid4().hex.upper()
    with connection() as db,atomic(db):
        asset=db.execute('SELECT id FROM assets WHERE id=?',(body.asset_id,)).fetchone()
        if not asset:raise HTTPException(404,'Asset does not exist')
        db.execute('''INSERT INTO incidents(id,asset_id,description,status,created_at,created_by,version)
             VALUES(?,?,?,'REPORTED',?,?,1)''',(inc_id,body.asset_id,description,utc_iso(),user['id']))
        event(db,inc_id,'REPORTED','Operator observation recorded. No AI diagnosis or operational action occurred.')
        audit(db,user['id'],'INCIDENT_CREATED','incident',inc_id)
    return {'id':inc_id,'status':'REPORTED','version':1}

@app.post('/api/incidents/{incident_id}/proposals',status_code=201)
def create_proposal(incident_id:str,body:ProposalCreate,user=Depends(require_write_permission('proposal:create'))):
    return propose(incident_id,user['id'],body.note)

@app.post('/api/incidents/{incident_id}/approve')
def approve_proposal(incident_id:str,body:ApprovalRequest,user=Depends(require_write_permission('proposal:approve'))):
    return approve(incident_id,body.proposal_id,body.expected_version,body.idempotency_key,user['id'])

@app.post('/api/incidents/{incident_id}/correct')
def correct_incident(incident_id:str,body:CorrectionRequest,user=Depends(require_write_permission('incident:correct'))):
    return correct(incident_id,body.new_asset_id,body.expected_version,user['id'])

@app.post('/api/dev/incidents/{incident_id}/inject-unknown')
def inject_unknown(incident_id:str,user=Depends(require_write_permission('proposal:approve'))):
    return simulate_unconfirmed(incident_id,user['id'])

@app.post('/api/dev/incidents/{incident_id}/reconcile/{operation_id}')
def reconcile_unknown(incident_id:str,operation_id:str,user=Depends(require_write_permission('proposal:approve'))):
    return reconcile_simulation(incident_id,operation_id,user['id'])

@app.get('/api/inventory')
def inventory(user=Depends(require_permission('assets:read'))):
    with connection() as db:
        parts=[dict(r) for r in db.execute('''SELECT s.*, (SELECT COUNT(*) FROM reservations r
            WHERE r.part_no=s.part_no AND r.state='ACTIVE') AS reserved
            FROM inventory_stock s ORDER BY part_no''')]
    for part in parts: part['available']=part['total']-part['reserved']
    return {'parts':parts,'inventory_kind':'SIMULATED_LOCAL_ONLY'}

@app.get('/api/work-orders')
def list_work_orders(user=Depends(require_permission('incident:read'))):
    with connection() as db:
        rows=[dict(r) for r in db.execute('SELECT * FROM work_orders ORDER BY created_at DESC')]
    return {'work_orders':rows}

@app.post('/api/incidents/{incident_id}/work-orders',status_code=201)
def create_work_order(incident_id:str,body:WorkOrderRequest,user=Depends(require_write_permission('workorder:manage'))):
    return work_order_create(incident_id,user['id'],body.assigned_to)

@app.post('/api/work-orders/{order_id}/submit')
def submit_work_order(order_id:str,body:CompletionRequest,user=Depends(require_write)):
    if user['role'] not in ('technician','operator','supervisor','admin'):
        raise HTTPException(403,'Role cannot submit work evidence')
    return work_order_complete(order_id,body.evidence_note,user['id'])

@app.post('/api/work-orders/{order_id}/verify')
def verify_work_order(order_id:str,user=Depends(require_write_permission('workorder:verify'))):
    return work_order_verify(order_id,user['id'])

@app.get('/api/knowledge')
def search_knowledge(q:str='',model:str|None=None,user=Depends(require_permission('evidence:read'))):
    return {'results':evidence_search(q,model),'notice':'Only simulated local reference notes are included.'}

@app.post('/api/knowledge/upload',status_code=201)
async def upload_knowledge(request:Request,model:str=Form(...),document:UploadFile=File(...),
                 user=Depends(require_write_permission('evidence:upload'))):
    """Index a small, permissioned English PDF as source-attributed text chunks.

    No OCR and no network upload. The user is responsible for licensing/consent.
    """
    import io
    import re
    import pypdf
    from .workflow import uid
    from .auth import audit
    data=await document.read(2_000_001)
    if len(data)>2_000_000 or not data.startswith(b'%PDF-'):
        raise HTTPException(422,'Upload must be a PDF smaller than 2 MB')
    if model not in ('AQUA-200','NOVA-300','ALL'):
        raise HTTPException(422,'Unknown asset model')
    filename=re.sub(r'[^a-zA-Z0-9_.-]','_',document.filename or 'manual.pdf')[:100]
    try:
        reader=pypdf.PdfReader(io.BytesIO(data),strict=False)
        if reader.is_encrypted:raise HTTPException(422,'Encrypted PDFs not supported')
        if len(reader.pages)>50:raise HTTPException(422,'Maximum 50 pages per document')
        chunks=[]
        for page_no,page in enumerate(reader.pages,1):
            text=re.sub(r'\s+',' ',page.extract_text() or '').strip()
            if text:
                for start in range(0,min(len(text),16000),850):
                    fragment=text[start:start+850].strip()
                    if len(fragment)>=30:chunks.append((uid('KB'),f'{filename} / page {page_no}',model,
                                            fragment,f'USER_UPLOADED_PDF: {filename}, page {page_no}'))
        if not chunks:raise HTTPException(422,'No extractable text; scanned PDFs require review/OCR outside this pilot')
        if len(chunks)>150:raise HTTPException(422,'Too many chunks')
    except HTTPException:raise
    except Exception as exc:
        raise HTTPException(422,'Unreadable PDF') from exc
    with connection() as db,atomic(db):
        db.executemany('INSERT INTO knowledge(id,title,asset_model,content,provenance) VALUES (?,?,?,?,?)',chunks)
        audit(db,user['id'],'KNOWLEDGE_IMPORTED','document',filename,{'chunks':len(chunks),'model':model})
    return {'filename':filename,'chunks_imported':len(chunks),'model':model,'notice':'PDF text indexed locally; verify manufacturer version and licensing.'}

@app.get('/api/incidents/{incident_id}/triage')
def triage(incident_id:str,user=Depends(require_permission('evidence:read'))):
    return local_triage(incident_id)

@app.get('/api/incidents/{incident_id}/evidence')
def evidence(incident_id:str,user=Depends(require_permission('evidence:read'))):
    return incident_evidence(incident_id)

@app.post('/api/incidents/{incident_id}/gemini-critique')
def gemini_review(incident_id:str,body:GeminiRequest,user=Depends(require_write_permission('evidence:read'))):
    return gemini_critique(incident_id,body.consent_to_send)

@app.post('/api/incidents/{incident_id}/gemini-specialists')
def gemini_specialists(incident_id:str,body:GeminiRequest,user=Depends(require_write_permission('evidence:read'))):
    return run_specialists(incident_id,body.consent_to_send)

@app.post('/api/sensors/readings',status_code=201)
def sensor_write(body:SensorCreate,user=Depends(require_write_permission('sensor:write'))):
    with connection() as db,atomic(db):
        if not db.execute('SELECT 1 FROM assets WHERE id=?',(body.asset_id,)).fetchone():
            raise HTTPException(404,'Unknown asset')
        cur=db.execute('''INSERT INTO sensor_readings(asset_id,measured_at,vibration_mm_s,temperature_c,source,created_by)
          VALUES(?,?,?,?,?,?)''',(body.asset_id,body.measured_at,body.vibration_mm_s,body.temperature_c,body.source,user['id']))
        audit(db,user['id'],'SENSOR_READING_RECORDED','asset',body.asset_id)
        pk=cur.lastrowid
    return {'id':pk,'source':body.source,'note':'Stored measurement; not a calibrated equipment diagnosis'}

@app.get('/api/sensors/{asset_id}/insights')
def insights(asset_id:str,user=Depends(require_permission('sensor:read'))):
    return sensor_insights(asset_id)

@app.get('/api/incidents/{incident_id}/agent-review')
def specialist_review(incident_id:str,user=Depends(require_permission('evidence:read'))):
    from .agents import agent_review
    return agent_review(incident_id)

@app.get('/api/audit')
def audit_list(user=Depends(require_permission('audit:read'))):
    with connection() as db:
        entries=[dict(r) for r in db.execute('''SELECT a.id,a.action,a.target_type,a.target_id,a.detail,a.created_at,
            u.username AS actor FROM audit_events a LEFT JOIN users u ON u.id=a.actor_id ORDER BY a.id DESC LIMIT 100''')]
    return {'events':entries}

@app.get('/api/users')
def users(user=Depends(require_permission('users:read'))):
    with connection() as db:
        rows=[dict(r) for r in db.execute('''SELECT id,username,role,active,created_at FROM users ORDER BY username''')]
    for row in rows:row['active']=bool(row['active'])
    return {'users':rows}

@app.post('/api/users',status_code=201)
def add_user(body:UserCreate,admin=Depends(require_write_permission('users:create'))):
    try:return make_user(body.username,body.password,body.role,admin['id'])
    except sqlite3.IntegrityError as exc:raise HTTPException(409,'Username already taken') from exc
    except ValueError as exc:raise HTTPException(422,str(exc)) from exc

@app.patch('/api/users/{user_id}')
def set_user_active(user_id:str,body:UserActive,admin=Depends(require_write_permission('users:manage'))):
    if user_id==admin['id'] and not body.active:raise HTTPException(400,'You cannot deactivate yourself')
    with connection() as db,atomic(db):
        row=db.execute('SELECT id,role,active FROM users WHERE id=?',(user_id,)).fetchone()
        if not row:raise HTTPException(404,'User not found')
        if row['role']=='admin' and row['active'] and not body.active:
            count=db.execute("SELECT COUNT(*) FROM users WHERE role='admin' AND active=1").fetchone()[0]
            if count<=1:raise HTTPException(400,'Cannot deactivate last administrator')
        db.execute('UPDATE users SET active=? WHERE id=?',(int(body.active),user_id))
        if not body.active:db.execute('DELETE FROM sessions WHERE user_id=?',(user_id,))
        audit(db,admin['id'],'USER_ACTIVATED' if body.active else 'USER_DEACTIVATED','user',user_id)
    return {'ok':True}

# Browser to server audio bridge. Optional Gemini SDK and API key.
@app.websocket('/api/voice/live')
async def live_voice(websocket:WebSocket):
    await serve_voice(websocket)
