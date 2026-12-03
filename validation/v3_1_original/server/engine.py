"""Incident engine. LLM outputs cannot authorize or commit a transaction.
This is a LOCAL SIMULATION with deterministic state transitions and real HTTP mock services.
"""
import os
import json
import re
import time
import uuid
import httpx
from datetime import datetime, timezone, timedelta
from collections import defaultdict
from .common import APPDB, open_db, utc, canon, digest, rows, obj, DomainError
from .seed import init_app_db
from .auth import Principal, require_role
from .policy import POLICIES
from .internal_auth import service_token
from . import readback as challenge_gate

INVENTORY_URL=os.getenv('INVENTORY_URL','http://127.0.0.1:8011').rstrip('/')
TERMINAL={'CANCELLED','COMPENSATED','REJECTED'}
BLOCKING={'SUBMITTING','UNCONFIRMED','COMPENSATING','INVALIDATED_HELD','ESCALATED','INVALIDATED'}

def uid(prefix):return f'{prefix}-{uuid.uuid4().hex[:8].upper()}'

def audit(db,inc,op,kind,payload):
    p=canon(payload)
    prev=db.execute('SELECT hash FROM audit ORDER BY seq DESC LIMIT 1').fetchone()
    previous=prev['hash'] if prev else 'GENESIS'
    t=utc(); h=digest({'previous':previous,'at':t,'incident':inc,'operation':op,'kind':kind,'payload':p})
    db.execute('INSERT INTO audit(at,incident_id,op_id,kind,payload,prev_hash,hash) VALUES(?,?,?,?,?,?,?)',(t,inc,op,kind,p,previous,h))

def verify_audit():
    with open_db(APPDB) as db:
        previous='GENESIS'; count=0
        for e in db.execute('SELECT * FROM audit ORDER BY seq'):
            expected=digest({'previous':previous,'at':e['at'],'incident':e['incident_id'],'operation':e['op_id'],'kind':e['kind'],'payload':e['payload']})
            if e['prev_hash']!=previous or e['hash']!=expected:
                return {'valid':False,'first_bad_seq':e['seq'],'checked':count}
            previous=e['hash'];count+=1
        return {'valid':True,'checked':count,'last_hash':previous}

def seed():init_app_db()

def all_assets():
    with open_db(APPDB) as db:return rows(db.execute('SELECT * FROM asset'))

def resolve_asset(s):
    val=(s or '').lower().strip()
    # Handles colloquial Hindi/Hinglish, digits, and Hindi Devanagari number words.
    patterns=[('P1',r'(?:pump|motor|पंप|पम्प)\s*(?:1|one|ek|एक|१|पहला)'),('P2',r'(?:pump|motor|पंप|पम्प)\s*(?:2|two|do|दो|२|दूसरा)'),('P3',r'(?:pump|motor|पंप|पम्प)\s*(?:3|three|teen|तीन|३|तीसरा)')]
    matches=[aid for aid,pat in patterns if re.search(pat,val,re.I)]
    for aid in ('P1','P2','P3'):
        if re.search(r'\b'+aid+r'\b',val,re.I): matches.append(aid)
    matches=list(dict.fromkeys(matches))
    if len(matches)==1:
        with open_db(APPDB) as db:
            a=obj(db.execute('SELECT * FROM asset WHERE id=?',(matches[0],)).fetchone())
        return {'matched':True,'asset':a,'needs_confirmation':True,'reason':'Read-back required for physical asset identity'}
    return {'matched':False,'candidates':all_assets(),'reason':'Ambiguous or missing pump identity; ask operator to clarify'}

def list_incidents():
    with open_db(APPDB) as db:
        return rows(db.execute('''SELECT i.*,a.name asset_name,a.feed FROM incident i JOIN asset a ON a.id=i.asset_id ORDER BY i.updated_at DESC'''))

def new_incident(asset_id,symptoms):
    with open_db(APPDB,True) as db:
        a=db.execute('SELECT id FROM asset WHERE id=?',(asset_id,)).fetchone()
        if not a: raise DomainError('Unknown asset. Use the asset registry first.',422)
        i=uid('INC');t=utc()
        db.execute("INSERT INTO incident(id,version,asset_id,symptoms,status,created_at,updated_at) VALUES(?,1,?,?,'ACTIVE',?,?)",(i,asset_id,symptoms,t,t))
        db.execute('INSERT INTO incident_version VALUES(?,?,?,?,?,?)',(i,1,asset_id,symptoms,'Initial report',t))
        audit(db,i,None,'INCIDENT_CREATED',{'asset_id':asset_id,'symptoms':symptoms,'simulated':True})
        return i

def get_incident(i):
    with open_db(APPDB) as db:
        inc=obj(db.execute('''SELECT i.*,a.name AS asset_name,a.model AS asset_model,a.feed AS asset_feed FROM incident i JOIN asset a ON a.id=i.asset_id WHERE i.id=?''',(i,)).fetchone())
        if not inc:raise DomainError('Incident not found',404)
        ops=rows(db.execute('SELECT * FROM operation WHERE incident_id=? ORDER BY created_at,id',(i,)))
        for op in ops:
            op['premises']=rows(db.execute('SELECT kind,ref,value FROM premise WHERE operation_id=?',(op['id'],)))
            op['dependencies']=rows(db.execute('SELECT parent_op,kind FROM dependency WHERE child_op=?',(op['id'],)))
            op['approval']=obj(db.execute('SELECT * FROM approval WHERE operation_id=? ORDER BY created_at DESC LIMIT 1',(op['id'],)).fetchone())
        a=rows(db.execute('SELECT * FROM audit WHERE incident_id=? ORDER BY seq DESC LIMIT 100',(i,)))
        for e in a:
            try:e['payload']=json.loads(e['payload'])
            except Exception:pass
        versions=rows(db.execute('SELECT * FROM incident_version WHERE incident_id=? ORDER BY version DESC',(i,)))
        corrections=rows(db.execute('SELECT id,incident_id,base_version,original_asset,proposed_asset,requester,state,hold_active,readback_text,readback_ack,expires_at,created_at,confirmed_at FROM correction WHERE incident_id=? ORDER BY created_at DESC',(i,)))
        return {'incident':inc,'operations':ops,'audit':a,'versions':versions,'corrections':corrections,'simulation':True}

def list_docs(asset_id=None,limit=30):
    with open_db(APPDB) as db:
        if asset_id:
            return rows(db.execute('SELECT * FROM knowledge WHERE asset_id IN (?,\'ALL\') ORDER BY kind,id LIMIT ?',(asset_id,limit)))
        return rows(db.execute('SELECT * FROM knowledge ORDER BY kind,id LIMIT ?',(limit,)))

def available_parts(asset_id):
    with open_db(APPDB) as db:
        a=db.execute('SELECT model FROM asset WHERE id=?',(asset_id,)).fetchone()
        if not a: raise DomainError('Unknown asset',404)
        return rows(db.execute('SELECT * FROM part WHERE model IN (?,\'ALL\')',(a['model'],)))

def network_graph():
    with open_db(APPDB) as db:
        return {'pumps':rows(db.execute('SELECT * FROM asset')),'tanks':rows(db.execute('SELECT * FROM tank')),
            'villages':rows(db.execute('SELECT * FROM village')),'simulated':True}

def impact_plan(asset_id, repair_low=2,repair_high=7):
    """One shared tank buffer per tank, never an independent full tank for each village."""
    graph=network_graph(); pumps={p['id']:p for p in graph['pumps']}
    if asset_id not in pumps: raise DomainError('Unknown pump',404)
    results=[]
    for tank in graph['tanks']:
        villages=[v for v in graph['villages'] if v['tank_id']==tank['id']]
        total_demand=sum(v['demand_klh'] for v in villages)
        pump_ids=[x.strip() for x in tank['pump_ids'].split(',')]
        remaining=sum(pumps[p]['flow_klh'] for p in pump_ids if p!=asset_id and pumps[p]['status']=='ACTIVE')
        # Other pumps' flow represents a scenario assumption; actual hydraulic behavior is unknown.
        deficit=max(0,total_demand-remaining)
        buffer_hours=round(tank['level_kl']/deficit,2) if deficit else None
        affected= sum(v['households'] for v in villages) if asset_id in pump_ids and deficit>0 else 0
        lo=0 if not buffer_hours else round(max(0,repair_low-buffer_hours),2)
        hi=0 if not buffer_hours else round(max(0,repair_high-buffer_hours),2)
        results.append({'tank_id':tank['id'],'tank_name':tank['name'],'villages':[v['name'] for v in villages],
            'households_at_risk':affected,'total_demand_klh':total_demand,'remaining_assumed_supply_klh':remaining,
            'net_drawdown_klh':deficit,'shared_buffer_hours':buffer_hours,
            'shortfall_hours_range':[lo,hi], 'scope':'affected households if repair exceeds shared buffer; not a verified forecast',
            'connected':asset_id in pump_ids})
    return {'asset_id':asset_id,'repair_hours_assumed':[repair_low,repair_high],
        'tanks':results,'assumptions':['Simulated tank levels and village demand','Flow from unaffected pumps assumed available','No hydraulic model, storage replenishment, or field calibration','One shared tank buffer across all villages served by that tank'],
        'options':[{'name':'Qualified inspection and repair','action':'Prepare approved maintenance work order','risk':'Physical intervention requires trained personnel'},
                   {'name':'Check alternate supply feasibility','action':'Supervisor reviews alternate operating plan; agent cannot switch pumps','risk':'No automatic operational switching'},
                   {'name':'Escalate with service warning','action':'Notify supervisor, document uncertainty','risk':'Possible water service delay'}],
        'simulated':True}

def snapshot():
    with open_db(APPDB) as db:
        inc=db.execute('SELECT COUNT(*) n FROM incident').fetchone()['n']
        active=db.execute("SELECT COUNT(*) n FROM incident WHERE status='ACTIVE'").fetchone()['n']
        committed=db.execute("SELECT COUNT(*) n FROM operation WHERE state='COMMITTED'").fetchone()['n']
        pending=db.execute("SELECT COUNT(*) n FROM operation WHERE state IN ('SUBMITTING','UNCONFIRMED','COMPENSATING','ESCALATED','INVALIDATED_HELD')").fetchone()['n']
        recent=rows(db.execute('SELECT * FROM audit ORDER BY seq DESC LIMIT 8'))
        for a in recent:
            try:a['payload']=json.loads(a['payload'])
            except Exception:pass
    return {'incidents':inc,'active_incidents':active,'committed_operations':committed,'attention_required':pending,
            'audit_valid':verify_audit()['valid'],'events':recent,'simulated':True}

def operation_premises_valid(db,op,inc):
    if op['kind'] in ('RESERVE','WORKORDER','NOTIFY'):
        try:p=json.loads(op['payload'])
        except Exception:return False
        if p['asset_id']!=inc['asset_id']:return False
        if op['kind']=='RESERVE':
            a=db.execute('SELECT model FROM asset WHERE id=?',(inc['asset_id'],)).fetchone()
            part=db.execute('SELECT model FROM part WHERE id=?',(op['part_id'],)).fetchone()
            return bool(a and part and part['model'] in (a['model'],'ALL'))
    return True

def check_conflicting(db,inc_id,current_op_id=None):
    rows_=db.execute('SELECT id,state,kind FROM operation WHERE incident_id=? AND state IN (\'SUBMITTING\',\'UNCONFIRMED\',\'COMPENSATING\',\'INVALIDATED\',\'INVALIDATED_HELD\',\'ESCALATED\')',(inc_id,)).fetchall()
    others=[r for r in rows_ if r['id']!=current_op_id]
    if others:raise DomainError('Conflicting earlier operation is unresolved; reconcile or obtain supervisor resolution before new commitment.')

def evidence_snapshot(incident_id):
    """Deterministic snapshot of facts that can change independently of incident version."""
    case=get_incident(incident_id)['incident']
    docs=list_docs(case['asset_id'])
    try:
        inventory=external_get('/state')
        stock=sorted((x['part_id'],x['on_hand']) for x in inventory.get('stock',[]))
        reservations=sorted((x['part_id'],x['qty'],x['state']) for x in inventory.get('reservations',[]) if x.get('state')=='ACTIVE')
        available=True
    except Exception:
        stock=[];reservations=[];available=False
    return digest({'case':{'id':case['id'],'version':case['version'],'asset':case['asset_id'],'symptoms':case['symptoms']},
                   'documents':[(d['id'],d['content']) for d in docs], 'stock':stock,'active_reservations':reservations,
                   'inventory_available':available})


def verify_analysis_for_proposal(db,i,version,analysis_id):
    result=db.execute('SELECT * FROM reasoning_snapshot WHERE id=?',(analysis_id,)).fetchone()
    if not result or result['incident_id']!=i or result['version']!=version:
        raise DomainError('Reasoning belongs to another incident or an obsolete version',409)
    # Outside the local write transaction: local app DB is already locked, but external state is independent.
    # A concurrent external write after this check is still revalidated by authoritative inventory at commit.
    if result['evidence_hash']!=evidence_snapshot(i):
        raise DomainError('Evidence changed since AI reasoning. Reinvestigate before using this proposal.',409)

def get_op(op_id):
    with open_db(APPDB) as db:
        o=obj(db.execute('SELECT * FROM operation WHERE id=?',(op_id,)).fetchone())
        if not o:raise DomainError('Operation not found',404)
        return o

def propose(i,kind='RESERVE',part_id=None,qty=1,description='',depends_on=None,analysis_id=None,principal=None,origin='human',override_reason=''):
    kind=kind.upper()
    if kind not in ('RESERVE','WORKORDER','NOTIFY'):raise DomainError('Unsupported action',422)
    if not isinstance(qty,int) or qty<=0:raise DomainError('Quantity must be a positive integer',422)
    with open_db(APPDB,True) as db:
        inc=db.execute('SELECT * FROM incident WHERE id=?',(i,)).fetchone()
        if not inc:raise DomainError('Incident not found',404)
        if inc['status']!='ACTIVE':raise DomainError('Incident is not active')
        ensure_no_correction_hold(db,i)
        if origin not in ('human','gemini'):
            raise DomainError('Unknown proposal origin',422)
        if origin=='gemini':
            if not analysis_id:
                raise DomainError('Gemini must provide a current verified analysis ID',409)
            verify_analysis_for_proposal(db,i,inc['version'],analysis_id)
            proof=db.execute('SELECT * FROM reasoning_snapshot WHERE id=?',(analysis_id,)).fetchone()
            if proof['mode']!='GEMINI_TEXT_REASONING' or proof['recommendation']!='PREPARE_RESERVATION':
                raise DomainError('Gemini cannot draft a reservation when evidence recommends inspection or has no verified model result',409)
        elif principal is not None:
            require_role(principal,2)
            if analysis_id:
                verify_analysis_for_proposal(db,i,inc['version'],analysis_id)
                proof=db.execute('SELECT recommendation FROM reasoning_snapshot WHERE id=?',(analysis_id,)).fetchone()
                if kind=='RESERVE' and proof['recommendation']!='PREPARE_RESERVATION':
                    if len(override_reason.strip())<20:
                        raise DomainError('Human reasoning override requires a 20+ character explanation',422)
                    audit(db,i,None,'HUMAN_RECOMMENDATION_OVERRIDE',{'analysis_id':analysis_id,'recommendation':proof['recommendation'],'actor':principal.user_id,'reason':override_reason.strip()})
        elif analysis_id:
            verify_analysis_for_proposal(db,i,inc['version'],analysis_id)
        if kind=='RESERVE':
            a=db.execute('SELECT model FROM asset WHERE id=?',(inc['asset_id'],)).fetchone()
            p=db.execute('SELECT * FROM part WHERE id=?',(part_id,)).fetchone()
            if not p or p['model'] not in (a['model'],'ALL'):raise DomainError('Part is not compatible with the current pump',422)
            target=part_id
        else:target=inc['asset_id']
        previous=rows(db.execute('SELECT * FROM operation WHERE incident_id=? AND kind=? AND target=? ORDER BY created_at,id',(i,kind,target)))
        for old in previous:
            if old['state'] not in TERMINAL:
                if old['state']=='PROPOSED' and json.loads(old['payload']).get('qty')==qty:
                    return old['id']
                raise DomainError('Earlier attempt for this target is still live. Use explicit amendment or resolve it first.')
        # Increment only after a verified terminal cancelled or compensated attempt, not after uncertainty/escalation.
        epoch=(max((o['epoch'] for o in previous),default=-1)+1) if previous else 0
        opkey=digest({'incident_id':i,'kind':kind,'target':target,'epoch':epoch})
        payload={'incident_id':i,'version':inc['version'],'asset_id':inc['asset_id'],'kind':kind,
                 'target':target,'part_id':part_id if kind=='RESERVE' else None,'qty':qty if kind=='RESERVE' else None,
                 'description':description or ('Maintenance inspection requested' if kind=='WORKORDER' else 'Operator notification')}
        opid=uid('OP');t=utc();tier=2 if kind=='RESERVE' else 3
        db.execute('''INSERT INTO operation(id,incident_id,version,kind,target,payload,payload_hash,op_key,epoch,part_id,qty,tier,state,created_at,updated_at)
         VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',(opid,i,inc['version'],kind,target,canon(payload),digest(payload),opkey,epoch,part_id if kind=='RESERVE' else None,qty if kind=='RESERVE' else None,tier,'PROPOSED',t,t))
        for premise,ref,value in [('ASSET_IS',inc['asset_id'],inc['asset_id']),('VERSION_IS',str(inc['version']),str(inc['version']))]:
            db.execute('INSERT INTO premise VALUES(?,?,?,?)',(opid,premise,ref,value))
        if kind=='RESERVE':db.execute('INSERT INTO premise VALUES(?,?,?,?)',(opid,'PART_FITS',part_id,inc['asset_id']))
        if depends_on:
            dep=db.execute('SELECT * FROM operation WHERE id=? AND incident_id=?',(depends_on,i)).fetchone()
            if not dep: raise DomainError('Invalid dependency operation',422)
            db.execute('INSERT INTO dependency VALUES(?,?,?)',(depends_on,opid,'REQUIRES'))
        audit(db,i,opid,'OPERATION_PROPOSED',{'kind':kind,'asset':inc['asset_id'],'target':target,'epoch':epoch,'payload_hash':digest(payload),'origin':origin,'analysis_id':analysis_id,'actor':principal.user_id if principal else None})
        return opid

def issue_readback(opid,principal):
    require_role(principal,2)
    with open_db(APPDB,True) as db:
        o=db.execute('SELECT * FROM operation WHERE id=?',(opid,)).fetchone()
        if not o:raise DomainError('Unknown operation',404)
        inc=db.execute('SELECT * FROM incident WHERE id=?',(o['incident_id'],)).fetchone()
        if o['state'] not in ('PROPOSED','AWAITING_APPROVAL'):raise DomainError('Operation is no longer awaiting confirmation')
        if o['version']!=inc['version']:raise DomainError('Old incident version: issue a new proposal')
        a=db.execute('SELECT * FROM asset WHERE id=?',(inc['asset_id'],)).fetchone()
        p=db.execute('SELECT name FROM part WHERE id=?',(o['part_id'],)).fetchone() if o['part_id'] else None
        if o['kind']=='RESERVE':
            readback=f'{a["name"]}, {a["feed"]}, part {o["part_id"]} ({p["name"]}), quantity {o["qty"]}, incident version {o["version"]}. Confirm only if all details are correct.'
        else:readback=f'{a["name"]}, {a["feed"]}, {o["kind"].lower()}, incident version {o["version"]}. A supervisor must approve.'
        code=challenge_gate.mint(db,'operation',opid,principal)
        display=readback+f' Verification code: {code}. Type the code to acknowledge the correct read-back.'
        db.execute("UPDATE operation SET state='AWAITING_APPROVAL',readback_text=?,readback_ack=0,updated_at=? WHERE id=?",(readback,utc(),opid))
        audit(db,o['incident_id'],opid,'READBACK_ISSUED',{'text':readback,'version':o['version'],'one_time_challenge_issued':True})
        return display

def acknowledge_readback(opid,principal,interrupted=False,code=''):
    require_role(principal,2)
    with open_db(APPDB,True) as db:
        o=db.execute('SELECT * FROM operation WHERE id=?',(opid,)).fetchone()
        if not o or o['state']!='AWAITING_APPROVAL':raise DomainError('No pending readback')
        accepted=challenge_gate.acknowledge(db,'operation',opid,principal,code,interrupted)
        db.execute('UPDATE operation SET readback_ack=?,updated_at=? WHERE id=?',(int(accepted),utc(),opid))
        audit(db,o['incident_id'],opid,'READBACK_INTERRUPTED' if interrupted else 'READBACK_ACKNOWLEDGED',{'requires_new_readback':interrupted})

def approve(opid,principal,confirmation=''):
    require_role(principal, 2)
    role=principal.role
    with open_db(APPDB,True) as db:
        o=db.execute('SELECT * FROM operation WHERE id=?',(opid,)).fetchone()
        if not o:raise DomainError('Unknown operation',404)
        inc=db.execute('SELECT * FROM incident WHERE id=?',(o['incident_id'],)).fetchone()
        if o['state']!='AWAITING_APPROVAL' or not o['readback_ack']:
            raise DomainError('Full read-back must be acknowledged before authorization')
        if inc['version']!=o['version']:raise DomainError('Stale read-back/approval: incident changed')
        require_role(principal,POLICIES[o['kind']].creator_tier)

        # A single-use server-issued read-back challenge binds explicit human approval.
        challenge_gate.assert_confirmation(db,'operation',opid,principal,confirmation)
        a=uid('APR')
        challenge_gate.consume(db,'operation',opid)
        db.execute('INSERT INTO approval VALUES(?,?,?,?,?,?,?)',(a,opid,o['version'],role,'explicit_demo_confirmation','CONFIRM '+opid+' [ONE-TIME-CODE-REDACTED]',utc()))
        db.execute("UPDATE operation SET state='APPROVED',approval_id=?,updated_at=? WHERE id=?",(a,utc(),opid))
        audit(db,o['incident_id'],opid,'APPROVED',{'approval_id':a,'actor':principal.user_id,'role':role,'version':o['version'],'server_session':principal.session_id})
        return a

def external_post(path,data,timeout=3):
    with httpx.Client(timeout=timeout) as client:
        r=client.post(INVENTORY_URL+path,json=data,headers={'X-JR-Internal-Key':service_token()})
        r.raise_for_status()
        return r.json()

def external_get(path,timeout=3):
    with httpx.Client(timeout=timeout) as client:
        r=client.get(INVENTORY_URL+path,headers={'X-JR-Internal-Key':service_token()})
        r.raise_for_status()
        return r.json()

def execute(opid,fault='none',principal=None):
    """Local preparation is atomic. External call is intentionally outside local transaction.
    Version may advance while HTTP is in flight; compensation closes the window.
    """
    require_role(principal,2)
    with open_db(APPDB,True) as db:
        o=db.execute('SELECT * FROM operation WHERE id=?',(opid,)).fetchone()
        if not o:raise DomainError('Unknown operation',404)
        require_role(principal,POLICIES[o['kind']].creator_tier)
        inc=db.execute('SELECT * FROM incident WHERE id=?',(o['incident_id'],)).fetchone()
        ensure_no_correction_hold(db,o['incident_id'])
        if o['state']=='COMMITTED':return get_op(opid) if False else {'state':'COMMITTED','idempotent_replay':True}
        if o['state'] not in ('APPROVED','NOT_COMMITTED'):raise DomainError('Operation is not approved for execution')
        if inc['version']!=o['version'] or not operation_premises_valid(db,o,inc):raise DomainError('Stale or invalid action premises')
        a=db.execute('SELECT * FROM approval WHERE id=? AND operation_id=? AND version=?',(o['approval_id'],opid,o['version'])).fetchone()
        if not a:raise DomainError('Current version-bound approval missing')
        check_conflicting(db,o['incident_id'],opid)
        ensure_dependency_ready(db,o)
        db.execute("UPDATE operation SET state='SUBMITTING',updated_at=? WHERE id=?",(utc(),opid))
        audit(db,o['incident_id'],opid,'SUBMITTING',{'op_key':o['op_key'],'version':o['version'],'fault_injection':fault,'payload_hash':o['payload_hash']})
        payload=json.loads(o['payload'])
    post={'key':o['op_key'],'incident_id':o['incident_id'],'payload_hash':o['payload_hash'],
          'delay_ms':2500 if fault=='slow' else 0,'drop_after_commit':fault=='drop'}
    if o['kind']=='RESERVE':post.update(part_id=o['part_id'],qty=o['qty']);route='/reserve'
    elif o['kind']=='WORKORDER':post.update(asset_id=payload['asset_id'],description=payload['description']);route='/workorders'
    else:post.update(text=payload['description']);route='/notify'
    try:
        result=external_post(route,post,timeout=0.6 if fault=='slow' else 3.5)
    except (httpx.HTTPError,ValueError) as exc:
        with open_db(APPDB,True) as db:
            cur=db.execute('SELECT state FROM operation WHERE id=?',(opid,)).fetchone()
            if cur and cur['state']=='SUBMITTING':
                db.execute("UPDATE operation SET state='UNCONFIRMED',needs_reconcile=1,updated_at=? WHERE id=?",(utc(),opid))
                audit(db,o['incident_id'],opid,'UNCONFIRMED',{'reason':str(exc)[:150],'reconcile_required':True})
        return {'state':'UNCONFIRMED','message':'External outcome unknown. Reconcile by the SAME operation key; never blind retry.'}
    if result.get('state')=='PENDING':
        with open_db(APPDB,True) as db:
            db.execute("UPDATE operation SET state='UNCONFIRMED',needs_reconcile=1,updated_at=? WHERE id=?",(utc(),opid))
            audit(db,o['incident_id'],opid,'UNCONFIRMED',{'reason':'External request still pending'})
        return {'state':'UNCONFIRMED'}
    if result.get('state')=='REJECTED':
        with open_db(APPDB,True) as db:
            db.execute("UPDATE operation SET state='REJECTED',updated_at=? WHERE id=?",(utc(),opid))
            audit(db,o['incident_id'],opid,'BACKEND_REJECTED',{'reason':result.get('reason')})
        return result
    if result.get('state')!='COMMITTED':raise DomainError('Unexpected external service response')
    stale=False
    with open_db(APPDB,True) as db:
        current=db.execute('SELECT * FROM incident WHERE id=?',(o['incident_id'],)).fetchone()
        latest=db.execute('SELECT * FROM operation WHERE id=?',(opid,)).fetchone()
        stale=current['version']!=o['version'] or latest['stale'] or not operation_premises_valid(db,latest,current)
        db.execute("UPDATE operation SET state=?,external_ref=?,needs_reconcile=0,updated_at=? WHERE id=?",('INVALIDATED' if stale else 'COMMITTED',result.get('external_ref'),utc(),opid))
        audit(db,o['incident_id'],opid,'STALE_LATE_SUCCESS' if stale else 'COMMITTED',{'external_ref':result.get('external_ref'),'version_current':current['version']})
    if stale:return _compensate(opid,source="confirmed_correction")
    return {'state':'COMMITTED','external_ref':result.get('external_ref')}

def is_held(db,opid):
    # Completed notification/irreversible child prevents silently undoing parent.
    child=db.execute('''SELECT child.* FROM dependency d JOIN operation child ON child.id=d.child_op WHERE d.parent_op=? AND child.state IN ('COMMITTED','ESCALATED','INVALIDATED_HELD')''',(opid,)).fetchall()
    return any(c['kind']=='NOTIFY' or c['state']=='INVALIDATED_HELD' for c in child)

def ensure_no_correction_hold(db,incident_id):
    held=db.execute("SELECT id,state FROM correction WHERE incident_id=? AND hold_active=1 ORDER BY created_at DESC LIMIT 1",(incident_id,)).fetchone()
    if held:
        raise DomainError('Incident under correction verification hold ('+held['state']+'). Confirm or reject before new commitments.',409)


def ensure_dependency_ready(db,op):
    for parent in db.execute('''SELECT parent.state,parent.kind,parent.version FROM dependency d
        JOIN operation parent ON parent.id=d.parent_op WHERE d.child_op=?''',(op['id'],)):
        if parent['state']!='COMMITTED' or parent['version']!=op['version']:
            raise DomainError('Dependent action blocked: upstream commitment is not currently valid',409)


def expire_corrections_once():
    """Expire in a standalone transaction so a later rejected readback can't roll it back."""
    now=utc()
    with open_db(APPDB,True) as db:
        found=rows(db.execute("SELECT id,incident_id FROM correction WHERE state='PENDING' AND expires_at<=?",(now,)))
        for c in found:
            db.execute("UPDATE correction SET state='EXPIRED',readback_ack=0,updated_at=? WHERE id=?",(now,c['id']))
            audit(db,c['incident_id'],None,'CORRECTION_EXPIRED',{'correction_id':c['id'],'hold_retained':True})
    return [c['id'] for c in found]


def _get_correction(db,cid):
    c=db.execute('SELECT * FROM correction WHERE id=?',(cid,)).fetchone()
    if not c: raise DomainError('Correction not found',404)
    return c


def begin_correction(incident_id,new_asset_id,principal,reason='Operator identified different pump',ttl_seconds=180):
    require_role(principal,2)
    if ttl_seconds<10 or ttl_seconds>900:raise DomainError('TTL must be 10–900 seconds',422)
    with open_db(APPDB,True) as db:
        inc=db.execute('SELECT * FROM incident WHERE id=?',(incident_id,)).fetchone()
        asset=db.execute('SELECT * FROM asset WHERE id=?',(new_asset_id,)).fetchone()
        if not inc:raise DomainError('Incident not found',404)
        if not asset:raise DomainError('Corrected pump not registered',422)
        if inc['asset_id']==new_asset_id:raise DomainError('Corrected pump must differ from current pump',422)
        ensure_no_correction_hold(db,incident_id)
        cid=uid('COR');t=utc()
        expires=(datetime.now(timezone.utc)+timedelta(seconds=ttl_seconds)).isoformat()
        db.execute('''INSERT INTO correction(id,incident_id,base_version,original_asset,proposed_asset,requester,requested_role,reason,state,hold_active,expires_at,created_at,updated_at)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                   (cid,incident_id,inc['version'],inc['asset_id'],new_asset_id,principal.user_id,principal.role,reason,'PENDING',1,expires,t,t))
        audit(db,incident_id,None,'CORRECTION_TENTATIVE',{'correction_id':cid,'base_version':inc['version'],'original_asset':inc['asset_id'],'proposed_asset':new_asset_id,'hold':True,'actor':principal.user_id})
        return {'correction_id':cid,'state':'PENDING','base_version':inc['version'],'from_asset':inc['asset_id'],'to_asset':new_asset_id,'expires_at':expires,'verification_hold':True}


def interrupt_correction_session(principal):
    """Model barge-in invalidates read-back receipt for that authenticated Live session."""
    require_role(principal,2)
    with open_db(APPDB,True) as db:
        corrections=rows(db.execute("SELECT id,incident_id FROM correction WHERE state='PENDING' AND readback_session=? AND readback_ack=1",(principal.session_id,)))
        challenge_gate.invalidate_session(db,principal.session_id)
        for c in corrections:
            db.execute('UPDATE correction SET readback_ack=0,updated_at=? WHERE id=?',(utc(),c['id']))
            audit(db,c['incident_id'],None,'LIVE_READBACK_INTERRUPTED',{'correction_id':c['id']})
    return len(corrections)

def issue_correction_readback(correction_id,principal):
    require_role(principal,2)
    expire_corrections_once()
    with open_db(APPDB,True) as db:
        c=_get_correction(db,correction_id)
        if c['state']!='PENDING':raise DomainError('Correction is not pending; restart or reject the old hold',409)
        if principal.user_id!=c['requester'] and principal.tier<3:raise DomainError('Only requesting operator or supervisor can read back this correction',403)
        inc=db.execute('SELECT version FROM incident WHERE id=?',(c['incident_id'],)).fetchone()
        if inc['version']!=c['base_version']:raise DomainError('Base version is stale; new confirmation required',409)
        a=db.execute('SELECT * FROM asset WHERE id=?',(c['proposed_asset'],)).fetchone()
        code=challenge_gate.mint(db,'correction',correction_id,principal)
        text=f'Correction {correction_id}: {a["name"]}, {a["feed"]}, model {a["model"]}, incident version {c["base_version"]}. No reservation is released until confirmation.'
        display=text+f' Verification code: {code}.'
        db.execute('UPDATE correction SET readback_text=?,readback_ack=0,readback_session=?,updated_at=? WHERE id=?',(text,principal.session_id,utc(),correction_id))
        audit(db,c['incident_id'],None,'CORRECTION_READBACK_ISSUED',{'correction_id':correction_id,'text':text,'session':principal.session_id,'one_time_challenge_issued':True})
        return {'correction_id':correction_id,'text':display,'state':'PENDING','acknowledged':False}


def acknowledge_correction_readback(correction_id,principal,interrupted=False,code=''):
    require_role(principal,2)
    expire_corrections_once()
    with open_db(APPDB,True) as db:
        c=_get_correction(db,correction_id)
        if c['state']!='PENDING' or not c['readback_text'] or c['readback_session']!=principal.session_id:
            raise DomainError('Issue a complete read-back in the same authenticated session',409)
        accepted=challenge_gate.acknowledge(db,'correction',correction_id,principal,code,interrupted)
        db.execute('UPDATE correction SET readback_ack=?,updated_at=? WHERE id=?',(int(accepted),utc(),correction_id))
        audit(db,c['incident_id'],None,'CORRECTION_READBACK_INTERRUPTED' if interrupted else 'CORRECTION_READBACK_ACK',{'correction_id':correction_id})
        return {'correction_id':correction_id,'acknowledged':not interrupted}


def checked_correction(db,cid,principal,confirmation):
    require_role(principal,2)
    c=_get_correction(db,cid)
    if c['state']!='PENDING' or not c['hold_active'] or c['expires_at']<=utc():raise DomainError('Correction expired or was resolved; no automatic resume',409)
    if c['requester']!=principal.user_id and principal.tier<3:raise DomainError('Correction belongs to another operator',403)
    if not c['readback_text'] or not c['readback_ack'] or c['readback_session']!=principal.session_id:
        raise DomainError('Complete an uninterrupted read-back in this authenticated session',409)
    # An authenticated, single-use token binds the explicit confirmation to this read-back.
    challenge_gate.assert_confirmation(db,'correction',cid,principal,confirmation)
    return c


def confirm_correction(cid,principal,confirmation):
    require_role(principal,2)
    expire_corrections_once()
    with open_db(APPDB) as db:
        c=db.execute('SELECT incident_id,proposed_asset,reason FROM correction WHERE id=?',(cid,)).fetchone()
        if not c:raise DomainError('Correction not found',404)
    return _apply_confirmed_correction(c['incident_id'],c['proposed_asset'],c['reason'],cid,principal,confirmation)


def reject_correction(cid,principal):
    require_role(principal,2)
    expire_corrections_once()
    with open_db(APPDB,True) as db:
        c=_get_correction(db,cid)
        if c['requester']!=principal.user_id and principal.tier<3:raise DomainError('Only requester or supervisor can dismiss hold',403)
        if c['state'] not in ('PENDING','EXPIRED'):raise DomainError('Correction already resolved',409)
        db.execute("UPDATE correction SET state='REJECTED',hold_active=0,readback_ack=0,updated_at=? WHERE id=?",(utc(),cid))
        audit(db,c['incident_id'],None,'CORRECTION_REJECTED',{'correction_id':cid,'no_version_bump':True,'must_revalidate_commit_premises':True})
        return {'correction_id':cid,'state':'REJECTED','verification_hold':False,'version_unchanged':True}


def recovery_allowed_after_correction(db,op):
    c=db.execute('''SELECT * FROM correction WHERE incident_id=? AND state='CONFIRMED'
                    AND base_version>=? ORDER BY confirmed_at DESC LIMIT 1''',(op['incident_id'],op['version'])).fetchone()
    return bool(c and {'operator':2,'supervisor':3}.get(c['confirmed_by_role'],0) >= POLICIES[op['kind']].recovery_tier)


def compensate(opid, principal):
    require_role(principal, 2)
    return _compensate(opid,source='manual',principal=principal)


def _compensate(opid, authorized_override=False, source="manual",principal=None):
    with open_db(APPDB,True) as db:
        o=db.execute('SELECT * FROM operation WHERE id=?',(opid,)).fetchone()
        if not o:raise DomainError('Unknown operation',404)
        if source == 'manual':
            require_role(principal, POLICIES[o['kind']].recovery_tier)
        elif source == 'confirmed_correction' and not recovery_allowed_after_correction(db,o):
            db.execute("UPDATE operation SET state='INVALIDATED_HELD',updated_at=? WHERE id=?",(utc(),opid))
            audit(db,o['incident_id'],opid,'INVALIDATED_HELD',{'reason':'Recovery requires supervisor authorization','source':source})
            return {'state':'INVALIDATED_HELD','reason':'Recovery authority insufficient'}
        if o['state']=='COMPENSATED':return {'state':'COMPENSATED','idempotent_replay':True}
        if o['state'] not in ('COMMITTED','INVALIDATED','COMPENSATING','INVALIDATED_HELD'):
            raise DomainError('Cannot compensate an action without a verified committed outcome')
        if o['kind']=='NOTIFY' or (is_held(db,opid) and not authorized_override):
            db.execute("UPDATE operation SET state='INVALIDATED_HELD',updated_at=? WHERE id=?",(utc(),opid))
            audit(db,o['incident_id'],opid,'INVALIDATED_HELD',{'reason':'Irreversible/dependent completed action; human resolution required'})
            return {'state':'INVALIDATED_HELD','message':'Human intervention required; dependent committed action cannot be safely undone.'}
        db.execute("UPDATE operation SET state='COMPENSATING',updated_at=? WHERE id=?",(utc(),opid))
        audit(db,o['incident_id'],opid,'COMPENSATING',{'external_ref':o['external_ref']})
    ckey='comp:'+o['op_key']
    try:
        result=external_post('/release' if o['kind']=='RESERVE' else '/workorders/cancel',{'key':ckey,'original_key':o['op_key']})
        status=external_get('/lookup/'+ckey)
        verified=status.get('state')=='COMMITTED' and result.get('state')=='COMMITTED'
        if verified and o['kind']=='RESERVE':
            original=external_get('/reservation/'+o['op_key'])
            verified=bool(original.get('found') and original['reservation']['state']=='RELEASED')
    except (httpx.HTTPError,ValueError) as exc:
        verified=False;result={'reason':str(exc)[:140]}
    with open_db(APPDB,True) as db:
        next_state='COMPENSATED' if verified else 'ESCALATED'
        db.execute('UPDATE operation SET state=?,updated_at=? WHERE id=?',(next_state,utc(),opid))
        audit(db,o['incident_id'],opid,next_state,{'verified':verified,'reason':result.get('reason',''),'external_key':ckey})
    return {'state':next_state,'verified':verified}

def _apply_confirmed_correction(i,new_asset_id,reason,correction_id,principal,confirmation):
    with open_db(APPDB,True) as db:
        inc=db.execute('SELECT * FROM incident WHERE id=?',(i,)).fetchone()
        if not inc:raise DomainError('Incident not found',404)
        c=checked_correction(db,correction_id,principal,confirmation)
        if c['incident_id']!=i or c['proposed_asset']!=new_asset_id or c['base_version']!=inc['version']:
            raise DomainError('Correction identity or base version changed; repeat read-back',409)
        a=db.execute('SELECT id FROM asset WHERE id=?',(new_asset_id,)).fetchone()
        if not a:raise DomainError('Invalid corrected equipment',422)
        challenge_gate.consume(db,'correction',correction_id)
        db.execute("UPDATE correction SET state='CONFIRMED',hold_active=0,confirmed_by_role=?,confirmed_at=?,updated_at=? WHERE id=?",(principal.role,utc(),utc(),correction_id))
        audit(db,i,None,'CORRECTION_CONFIRMED',{'correction_id':correction_id,'actor':principal.user_id,'authorized_fact_only':True})
        if new_asset_id==inc['asset_id']:
            return {'changed':False,'reason':'No asset change','incident':i,'version':inc['version']}
        version=inc['version']+1
        db.execute('UPDATE incident SET version=?,asset_id=?,updated_at=? WHERE id=? AND version=?',(version,new_asset_id,utc(),i,inc['version']))
        db.execute('INSERT INTO incident_version VALUES(?,?,?,?,?,?)',(i,version,new_asset_id,inc['symptoms'],reason,utc()))
        audit(db,i,None,'ASSET_CORRECTED',{'old_asset':inc['asset_id'],'new_asset':new_asset_id,'new_version':version,'reason':reason})
        old=rows(db.execute('SELECT * FROM operation WHERE incident_id=? AND version<? ORDER BY created_at DESC',(i,version)))
        to_comp=[];needs_reconcile=[];held=[]
        current=db.execute('SELECT * FROM incident WHERE id=?',(i,)).fetchone()
        for op in old:
            if op['state'] in ('CANCELLED','COMPENSATED','REJECTED'):continue
            if operation_premises_valid(db,op,current):
                audit(db,i,op['id'],'CARRIED_FORWARD',{'new_version':version,'premises':'still_valid','original_approval_not_reused':True})
                continue
            if op['state'] in ('PROPOSED','AWAITING_APPROVAL','APPROVED','NOT_COMMITTED'):
                db.execute("UPDATE operation SET state='CANCELLED',stale=1,updated_at=? WHERE id=?",(utc(),op['id']))
                audit(db,i,op['id'],'CANCELLED',{'due_to':'asset_correction'})
            elif op['state'] in ('SUBMITTING','UNCONFIRMED'):
                db.execute('UPDATE operation SET stale=1,needs_reconcile=1,updated_at=? WHERE id=?',(utc(),op['id']))
                audit(db,i,op['id'],'STALE_PENDING_RECONCILIATION',{'state':op['state']})
                needs_reconcile.append(op['id'])
            elif op['state'] in ('COMMITTED','INVALIDATED','INVALIDATED_HELD'):
                if op['kind']=='NOTIFY' or is_held(db,op['id']) or principal.tier < POLICIES[op['kind']].recovery_tier:
                    db.execute("UPDATE operation SET state='INVALIDATED_HELD',stale=1,updated_at=? WHERE id=?",(utc(),op['id']))
                    audit(db,i,op['id'],'INVALIDATED_HELD',{'reason':'Irreversible dependent action'})
                    held.append(op['id'])
                else:
                    db.execute("UPDATE operation SET state='INVALIDATED',stale=1,updated_at=? WHERE id=?",(utc(),op['id']))
                    audit(db,i,op['id'],'INVALIDATED',{'reason':'Asset premise changed'})
                    to_comp.append(op['id'])
            elif op['state'] in ('COMPENSATING','ESCALATED'):
                db.execute('UPDATE operation SET stale=1,updated_at=? WHERE id=?',(utc(),op['id']))
                audit(db,i,op['id'],'CORRECTION_DURING_RECOVERY',{'previous_state':op['state'],'compensation_not_cancelled':True})
    outcomes={}
    for oid in to_comp:outcomes[oid]=_compensate(oid,source='confirmed_correction')
    return {'changed':True,'new_version':version,'new_asset':new_asset_id,'compensations':outcomes,
            'needs_reconciliation':needs_reconcile,'held':held,'simulated':True}

def reconcile(opid):
    o=get_op(opid)
    if o['state'] not in ('SUBMITTING','UNCONFIRMED','ESCALATED','INVALIDATED','COMPENSATING'):
        return {'state':o['state'],'message':'No pending uncertain external outcome'}
    try:res=external_get('/lookup/'+o['op_key'])
    except httpx.HTTPError:
        with open_db(APPDB,True) as db:
            cur=db.execute('SELECT * FROM operation WHERE id=?',(opid,)).fetchone()
            if cur['state']!='ESCALATED':db.execute("UPDATE operation SET state='UNCONFIRMED',needs_reconcile=1 WHERE id=?",(opid,))
            audit(db,o['incident_id'],opid,'LOOKUP_UNAVAILABLE',{'no_retry':True})
        return {'state':'UNCONFIRMED' if o['state']!='ESCALATED' else 'ESCALATED','message':'Lookup unavailable; no retry'}
    state=res['state']
    if state=='PENDING':return {'state':'UNCONFIRMED','message':'External request still processing. New conflicting commits blocked.'}
    if state=='NOT_FOUND':
        with open_db(APPDB,True) as db:
            inc=db.execute('SELECT * FROM incident WHERE id=?',(o['incident_id'],)).fetchone()
            cur=db.execute('SELECT * FROM operation WHERE id=?',(opid,)).fetchone()
            if cur['stale'] or inc['version']!=cur['version']:
                db.execute("UPDATE operation SET state='CANCELLED',needs_reconcile=0 WHERE id=?",(opid,))
                audit(db,o['incident_id'],opid,'CONFIRMED_NOT_COMMITTED_STALE',{'authoritative_lookup':True})
                return {'state':'CANCELLED','verified_not_committed':True}
            db.execute("UPDATE operation SET state='NOT_COMMITTED',needs_reconcile=0 WHERE id=?",(opid,))
            audit(db,o['incident_id'],opid,'CONFIRMED_NOT_COMMITTED',{'same_key_retry_permitted':True})
        return {'state':'NOT_COMMITTED','message':'Authoritatively not committed; same-key manual retry is allowed'}
    if state=='REJECTED':
        with open_db(APPDB,True) as db:
            db.execute("UPDATE operation SET state='REJECTED',needs_reconcile=0 WHERE id=?",(opid,))
            audit(db,o['incident_id'],opid,'RECONCILED_REJECTED',{})
        return {'state':'REJECTED'}
    if state!='COMMITTED':return {'state':'UNCONFIRMED','message':'Unknown response; no retry'}
    with open_db(APPDB,True) as db:
        inc=db.execute('SELECT * FROM incident WHERE id=?',(o['incident_id'],)).fetchone()
        current=db.execute('SELECT * FROM operation WHERE id=?',(opid,)).fetchone()
        stale=current['stale'] or inc['version']!=current['version'] or not operation_premises_valid(db,current,inc)
        db.execute('UPDATE operation SET state=?,external_ref=?,needs_reconcile=0,updated_at=? WHERE id=?',('INVALIDATED' if stale else 'COMMITTED',res.get('external_ref'),utc(),opid))
        audit(db,o['incident_id'],opid,'RECONCILED_LATE_COMMIT' if stale else 'RECONCILED_COMMITTED',{'stale':bool(stale),'external_ref':res.get('external_ref')})
    if stale:return _compensate(opid,source="confirmed_correction")
    return {'state':'COMMITTED','external_ref':res.get('external_ref'),'reconciled':True}

def amend_reservation(opid,qty,principal):
    require_role(principal,2)
    """Amendment path releases old reservation and starts new epoch, never overwrites a payload."""
    old=get_op(opid)
    if old['kind']!='RESERVE':raise DomainError('Only reservations may be amended')
    if old['state']!='COMMITTED':raise DomainError('Resolve existing operation before amendment')
    r=compensate(opid,principal)
    if r['state']!='COMPENSATED':return {'state':r['state'],'message':'Cannot create amended reservation'}
    new=propose(old['incident_id'],'RESERVE',old['part_id'],qty)
    return {'state':'AWAITING_NEW_APPROVAL','operation_id':new,'old_released':True}

def audit_export():
    with open_db(APPDB) as db:return {'audit':rows(db.execute('SELECT * FROM audit ORDER BY seq')),'verification':verify_audit()}

def metrics():
    with open_db(APPDB) as db:
        x=rows(db.execute('SELECT * FROM metric ORDER BY at DESC LIMIT 500'))
        n=db.execute("SELECT COUNT(*) n FROM operation WHERE state='COMMITTED'").fetchone()['n']
        bad=db.execute("SELECT COUNT(*) n FROM operation WHERE state IN ('ESCALATED','INVALIDATED_HELD')").fetchone()['n']
    values=defaultdict(list)
    for row in x:values[row['kind']].append(row['value'])
    def percentile(a,p):
        if not a:return None
        a=sorted(a);return round(a[min(len(a)-1,int((len(a)-1)*p))],1)
    return {'samples':len(x),'latency_p50_ms':percentile(values['first_audio_ms'],.5),
            'latency_p95_ms':percentile(values['first_audio_ms'],.95),
            'committed_current':n,'needs_human':bad,
            'gemini_input_tokens_measured':int(sum(values['gemini_input_tokens'])),
            'gemini_output_tokens_measured':int(sum(values['gemini_output_tokens'])),
            'reasoning_runs_measured':len(values['reasoning_ms']),
            'cost_per_incident_usd':None,
            'note':'No fabricated metrics. Cost requires measured model usage and current rate card.'}

def record_metric(kind,val,meta=None):
    with open_db(APPDB,True) as db:db.execute('INSERT INTO metric(at,kind,value,meta) VALUES(?,?,?,?)',(utc(),kind,float(val),canon(meta or {})))

def sweep_reconciliation_deadlines(unknown_age_s=60, hold_age_s=300):
    """Escalate long-unknown outcomes; retain them for eventual reconciliation.
    A late success can STILL arrive after escalation, and must be checked by key.
    """
    now=datetime.now(timezone.utc);changed=[]
    with open_db(APPDB,True) as db:
        pending=rows(db.execute("SELECT * FROM operation WHERE state IN ('UNCONFIRMED','INVALIDATED_HELD')"))
        for o in pending:
            try:age=(now-datetime.fromisoformat(o['updated_at'])).total_seconds()
            except Exception:continue
            if o['state']=='UNCONFIRMED' and age>unknown_age_s:
                db.execute("UPDATE operation SET state='ESCALATED',needs_reconcile=1,updated_at=? WHERE id=?",(utc(),o['id']))
                audit(db,o['incident_id'],o['id'],'RECONCILIATION_TIMEOUT',{'age_seconds':round(age,1),'still_may_have_committed':True,'reconcile_before_any_retry':True})
                changed.append(o['id'])
            elif o['state']=='INVALIDATED_HELD' and age>hold_age_s:
                # Update timestamp so the alert doesn't repeat on every sweep; do not undo.
                db.execute('UPDATE operation SET updated_at=? WHERE id=?',(utc(),o['id']))
                audit(db,o['incident_id'],o['id'],'INVALIDATED_HOLD_ALERT',{'age_seconds':round(age,1),'requires_human_revalidation_or_child_resolution':True})
                changed.append(o['id'])
    return changed

def reconcile_pending_once(limit=30):
    """Read-only lookup of uncertain operations; never automatically re-send a reserve call."""
    with open_db(APPDB) as db:
        pending=rows(db.execute("SELECT id FROM operation WHERE state='UNCONFIRMED' ORDER BY updated_at LIMIT ?",(limit,)))
    outcomes=[]
    for o in pending:
        try:outcomes.append({'id':o['id'],'result':reconcile(o['id'])})
        except Exception as exc:outcomes.append({'id':o['id'],'error':str(exc)[:120]})
    return outcomes


def resolve_held(opid,decision,principal,evidence):
    """Explicit demo-supervisor resolution for invalidated-held actions.
    Not production authentication; human evidence must attest to out-of-band resolution.
    """
    require_role(principal,3)
    role=principal.role
    if not evidence or len(evidence.strip())<20:raise DomainError('Provide detailed human resolution evidence (20+ characters)',422)
    if decision not in ('revalidate','release_parent'):raise DomainError('Choose revalidate or release_parent',422)
    with open_db(APPDB,True) as db:
        o=db.execute('SELECT * FROM operation WHERE id=?',(opid,)).fetchone()
        if not o or o['state']!='INVALIDATED_HELD':raise DomainError('Operation is not held for human resolution')
        inc=db.execute('SELECT * FROM incident WHERE id=?',(o['incident_id'],)).fetchone()
        if decision=='revalidate':
            if not operation_premises_valid(db,o,inc):
                raise DomainError('Changed asset/part premises remain invalid; cannot revalidate old operation')
            approval_id=uid('APR')
            db.execute('INSERT INTO approval VALUES(?,?,?,?,?,?,?)',(approval_id,opid,inc['version'],'supervisor','manual_revalidation_demo',evidence,utc()))
            db.execute("UPDATE operation SET state='COMMITTED',approval_id=?,stale=0,updated_at=? WHERE id=?",(approval_id,utc(),opid))
            audit(db,o['incident_id'],opid,'MANUAL_REVALIDATED',{'current_version':inc['version'],'evidence':evidence,'role':role,'not_a_new_external_commit':True})
            return {'state':'COMMITTED','human_revalidated':True}
        if o['kind']=='NOTIFY':
            audit(db,o['incident_id'],opid,'IRREVERSIBLE_NOTICE_ACKNOWLEDGED',{'evidence':evidence,'cannot_undo_notification':True})
            raise DomainError('A sent notification cannot be reversed; send a superseding notice and keep its audit record')
        audit(db,o['incident_id'],opid,'HUMAN_DEPENDENCY_RESOLUTION',{'decision':decision,'evidence':evidence,'role':role,'responsibility':'human confirms downstream dependency addressed'})
    # Deliberately explicit override; the named human owns the stated risk.
    return _compensate(opid,authorized_override=True,source='supervisor_resolution',principal=principal)
