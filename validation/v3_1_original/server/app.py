"""Local demonstration gateway with server-derived demo sessions.
No real-world pump control or production authentication. Bind only 127.0.0.1.
"""
import os
import json
import time
import asyncio
import httpx
from pathlib import Path
from contextlib import asynccontextmanager
import importlib.metadata
from fastapi import FastAPI, HTTPException, WebSocket, Request
from fastapi.responses import FileResponse, Response, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from . import auth, policy
from . import engine
from . import reasoning
from starlette.middleware.trustedhost import TrustedHostMiddleware
from .common import ROOT, APPDB, DomainError, utc, open_db
from .live import websocket_live
from .gemini_config import select_route

async def _reconciliation_watchdog():
    """Read-only key lookups; escalation only, never blindly resend a reservation."""
    import logging
    while True:
        await asyncio.sleep(5)
        try:
            await asyncio.to_thread(engine.reconcile_pending_once)
            await asyncio.to_thread(engine.sweep_reconciliation_deadlines)
            await asyncio.to_thread(engine.expire_corrections_once)
        except Exception as exc:
            logging.getLogger(__name__).warning('Recovery watchdog error: %s',exc)

@asynccontextmanager
async def lifespan(app):
    engine.seed()
    task=asyncio.create_task(_reconciliation_watchdog())
    try:
        yield
    finally:
        task.cancel()
        await asyncio.gather(task,return_exceptions=True)

app=FastAPI(title='JalRakshak Resolve',description='SIMULATED water operations, Gemini Live voice, guarded transaction recovery',version='3.1',lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=['127.0.0.1','localhost','testserver'])
app.mount('/assets',StaticFiles(directory=str(ROOT/'web')),name='web')

@app.middleware('http')
async def demo_security(request: Request, call_next):
    path=request.url.path
    if request.method in ('POST','PUT','PATCH','DELETE'):
        origin=request.headers.get('origin')
        if origin:
            from urllib.parse import urlsplit
            parsed=urlsplit(origin)
            if parsed.netloc!=request.headers.get('host') or parsed.scheme not in ('http','https'):
                return JSONResponse(status_code=403,content={'detail':'Cross-origin state change blocked','simulated':True})
    if path.startswith('/api/') and path not in ('/api/login','/api/session','/api/health'):
        try:request.state.principal=auth.from_request(request)
        except DomainError as exc:
            return JSONResponse(status_code=exc.status_code,content={'detail':exc.detail,'simulated':True})
    return await call_next(request)


@app.exception_handler(DomainError)
async def handler(request:Request,exc:DomainError):return JSONResponse(status_code=exc.status_code,content={'detail':exc.detail,'simulated':True})

class ReasoningRequest(BaseModel):
    gemini:bool=True
class LoginIn(BaseModel):
    username:str
    pin:str
class CorrectionConfirm(BaseModel):
    confirmation:str
class IncidentIn(BaseModel):
    asset_id:str; symptoms:str=Field(min_length=3,max_length=1500)
class Intake(BaseModel):text:str=Field(min_length=3,max_length=1500)
class Proposal(BaseModel):kind:str='RESERVE';part_id:str|None=None;qty:int=Field(default=1,ge=1,le=100);description:str='';depends_on:str|None=None;analysis_id:str|None=None;override_reason:str=''
class Approval(BaseModel):confirmation:str
class Correct(BaseModel):asset_id:str;reason:str='Correction from operator'
class Execution(BaseModel):fault:str='none'
class ReadbackAck(BaseModel):interrupted:bool=False;code:str=''
class Amendment(BaseModel):qty:int=Field(ge=1,le=100)
class HeldResolution(BaseModel):
    decision:str
    evidence:str=Field(min_length=20,max_length=1500)
class Feedback(BaseModel):role:str='field operator';notes:str=Field(min_length=5,max_length=2000)
class Metric(BaseModel):kind:str;value:float;meta:dict={}

@app.get('/')
def index():return FileResponse(ROOT/'web'/'index.html')

@app.post('/api/login')
def login(p:LoginIn):
    token,principal=auth.demo_login(p.username,p.pin)
    response=JSONResponse({'signed_in':True,'user_id':principal.user_id,'role':principal.role,'simulation':True})
    response.set_cookie(auth.COOKIE,token,httponly=True,samesite='strict',secure=False,max_age=8*3600,path='/')
    return response

@app.get('/api/session')
def session(request:Request):
    try:
        principal=auth.from_request(request)
        return {'authenticated':True,'user_id':principal.user_id,'role':principal.role,'security':'LOCAL DEMO SERVER SESSION'}
    except DomainError:
        return {'authenticated':False,'security':'LOCAL DEMO SERVER SESSION'}

@app.post('/api/logout')
def logout(request:Request):
    auth.logout(request.cookies.get(auth.COOKIE))
    response=JSONResponse({'signed_out':True})
    response.delete_cookie(auth.COOKIE,path='/')
    return response

@app.get('/api/policy')
def security_policy():return {'simulated':True,'rows':policy.as_table()}


@app.get('/api/health')
def health():
    try:
        with httpx.Client(timeout=0.7) as c:r=c.get(engine.INVENTORY_URL+'/health');external=r.status_code==200
    except Exception:external=False
    try:sdk_version=importlib.metadata.version('google-genai')
    except importlib.metadata.PackageNotFoundError:sdk_version=None
    return {'status':'ok','inventory_online':external,'sdk_version':sdk_version,
        'api_route':select_route().provider,'api_version':select_route().api_version,'api_key_configured':select_route().configured,
        'live_model':os.getenv('GEMINI_LIVE_MODEL','gemini-3.8-live'),
        'reasoning_model':os.getenv('GEMINI_REASONING_MODEL','gemini-3.8-flash'),
        'project':'JalRakshak Resolve','team':'The Hallucinators','simulated':True,
        'security':'LOCAL ONLY — authenticated demo sessions, NOT production identity or physical equipment control'}

@app.get('/api/bootstrap')
def boot():
    try: external=engine.external_get('/state')
    except Exception as exc: external={'offline':True,'error':str(exc)[:120],'stock':[],'reservations':[],'workorders':[]}
    return {'overview':engine.snapshot(),'incidents':engine.list_incidents(),'network':engine.network_graph(),
     'assets':engine.all_assets(),'parts':engine.available_parts('P2')+engine.available_parts('P3'),
     'documents':engine.list_docs(),'inventory':external,'metrics':engine.metrics(),'config':health()}

@app.get('/api/assets')
def assets():return engine.all_assets()
@app.get('/api/network')
def network():return engine.network_graph()
@app.get('/api/knowledge')
def knowledge(asset_id:str|None=None):return engine.list_docs(asset_id)
@app.get('/api/incidents')
def incidents():return engine.list_incidents()
@app.get('/api/incidents/{i}')
def incident(i:str):return engine.get_incident(i)
@app.get('/api/incidents/{i}/plan')
def plan(i:str):return engine.impact_plan(engine.get_incident(i)['incident']['asset_id'])
@app.get('/api/incidents/{i}/reasoning')
def offline_reason(i:str):
    # Safe, read-only preview; GET must never spend paid Gemini tokens.
    return reasoning.analyze(i,use_ai=False)

@app.post('/api/incidents/{i}/reasoning')
def model_reason(i:str,p:ReasoningRequest,request:Request):
    return reasoning.analyze(i,use_ai=p.gemini)
@app.get('/api/parts/{asset_id}')
def parts(asset_id:str):return engine.available_parts(asset_id)
@app.get('/api/resolve')
def resolve(text:str):return engine.resolve_asset(text)
@app.post('/api/incidents')
def create_inc(p:IncidentIn):return {'incident_id':engine.new_incident(p.asset_id,p.symptoms),'simulated':True}
@app.post('/api/intake')
def intake(p:Intake):
    resolution=engine.resolve_asset(p.text)
    if not resolution['matched']:return {'needs_clarification':True,'resolution':resolution}
    incident_id=engine.new_incident(resolution['asset']['id'],p.text)
    return {'incident_id':incident_id,'resolution':resolution,'readback_required':True}
@app.post('/api/incidents/{i}/proposals')
def proposal(i:str,p:Proposal,request:Request):return {'operation_id':engine.propose(i,p.kind,p.part_id,p.qty,p.description,p.depends_on,analysis_id=p.analysis_id,principal=request.state.principal,override_reason=p.override_reason),'state':'PROPOSED'}
@app.post('/api/incidents/{i}/correct')
def correction(i:str,p:Correct,request:Request):
    return engine.begin_correction(i,p.asset_id,request.state.principal,reason=p.reason)

@app.post('/api/corrections/{cid}/readback')
def correction_readback(cid:str,request:Request):return engine.issue_correction_readback(cid,request.state.principal)

@app.post('/api/corrections/{cid}/readback-ack')
def correction_ack(cid:str,p:ReadbackAck,request:Request):return engine.acknowledge_correction_readback(cid,request.state.principal,p.interrupted,p.code)

@app.post('/api/corrections/{cid}/confirm')
def confirm_correction(cid:str,p:CorrectionConfirm,request:Request):
    return engine.confirm_correction(cid,request.state.principal,p.confirmation)

@app.post('/api/corrections/{cid}/reject')
def reject_correction(cid:str,request:Request):return engine.reject_correction(cid,request.state.principal)

@app.post('/api/operations/{opid}/readback')
def readback(opid:str,request:Request):return {'text':engine.issue_readback(opid,request.state.principal),'status':'AWAITING_APPROVAL','instructions':'Check the equipment identity and type the one-time displayed challenge code before approval.'}
@app.post('/api/operations/{opid}/readback-ack')
def ack(opid:str,p:ReadbackAck,request:Request):
    engine.acknowledge_readback(opid,request.state.principal,p.interrupted,p.code);return {'acknowledged':not p.interrupted}
@app.post('/api/operations/{opid}/approve')
def approve(opid:str,p:Approval,request:Request):return {'approval_id':engine.approve(opid,request.state.principal,p.confirmation),'state':'APPROVED','server_verified_demo_session':True}
@app.post('/api/operations/{opid}/execute')
def execute(opid:str,p:Execution,request:Request):
    if p.fault not in ('none','drop','slow'):raise DomainError('Unknown fault mode',422)
    return engine.execute(opid,p.fault,principal=request.state.principal)
@app.post('/api/operations/{opid}/reconcile')
def reconcile(opid:str):return engine.reconcile(opid)
@app.post('/api/operations/{opid}/compensate')
def comp(opid:str,request:Request):return engine.compensate(opid,request.state.principal)
@app.post('/api/operations/{opid}/resolve-held')
def held_resolution(opid:str,p:HeldResolution,request:Request):return engine.resolve_held(opid,p.decision,request.state.principal,p.evidence)
@app.post('/api/operations/{opid}/amend')
def amend(opid:str,p:Amendment,request:Request):return engine.amend_reservation(opid,p.qty,request.state.principal)
@app.get('/api/operations/{opid}')
def op(opid:str):return engine.get_op(opid)
@app.get('/api/metrics')
def metrics():return engine.metrics()
@app.post('/api/metrics')
def measure(p:Metric):engine.record_metric(p.kind,p.value,p.meta);return {'recorded':True}
@app.get('/api/audit')
def audit():return engine.audit_export()
@app.post('/api/feedback')
def feedback(p:Feedback):
    with open_db(APPDB,True) as db:db.execute('INSERT INTO feedback(at,incident_id,role,notes) VALUES(?,?,?,?)',(utc(),None,p.role,p.notes))
    return {'recorded':True,'note':'Submitted as local DEMO feedback, not a real external operator interview'}

@app.get('/api/export')
def export_all():
    result={'exported_at':utc(),'simulated':True,'incidents':engine.list_incidents(),'network':engine.network_graph(),'audit':engine.audit_export(),'metrics':engine.metrics()}
    return Response(json.dumps(result,indent=2,ensure_ascii=False),media_type='application/json',headers={'Content-Disposition':'attachment; filename=jalrakshak-simulated-report.json'})

@app.post('/api/reset')
def reset(request:Request):
    auth.require_role(request.state.principal,3)
    with open_db(APPDB) as db:
        busy=db.execute("SELECT COUNT(*) n FROM operation WHERE state IN ('SUBMITTING','UNCONFIRMED','COMPENSATING')").fetchone()['n']
        if busy:raise DomainError('Cannot reset while an external operation is in flight or uncertain. Reconcile first.')
    try:
        remote=engine.external_get('/state')
        if any(r['state']=='PENDING' for r in remote.get('request_log',[])):
            raise DomainError('Cannot reset while mock service has in-flight requests.')
        engine.external_post('/reset',{})
    except Exception as exc:raise DomainError('Mock service must be online to reset both independent stores: '+str(exc),503)
    from .seed import init_app_db
    init_app_db(reset=True)
    auth.restore_verified_session_after_reset(request.cookies.get(auth.COOKIE),request.state.principal)
    return {'reset':True,'warning':'All SIMULATED local incidents and audit data deleted; use export first.'}

@app.websocket('/ws/live')
async def live(ws:WebSocket):
    from urllib.parse import urlsplit
    origin=ws.headers.get('origin')
    if origin:
        parsed=urlsplit(origin)
        if parsed.scheme not in ('http','https') or parsed.netloc!=ws.headers.get('host'):
            await ws.accept();await ws.send_json({'type':'error','message':'Cross-origin voice connection blocked'});await ws.close(code=1008);return
    try:principal=auth.from_websocket(ws)
    except DomainError as exc:
        await ws.accept()
        await ws.send_json({'type':'error','message':exc.detail})
        await ws.close(code=1008)
        return
    await websocket_live(ws,principal)

