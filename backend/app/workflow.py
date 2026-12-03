"""Deterministic safety engine. No model has direct database write authority.

All reservations are LOCAL SIMULATIONS. This code does not contact a real vendor.
"""
import hashlib
import json
import sqlite3
from uuid import uuid4

from fastapi import HTTPException
from .auth import audit, utc_iso
from .db import atomic, connection


def uid(prefix):
    return prefix + '-' + uuid4().hex[:16].upper()


def asdict(row):
    return dict(row) if row else None


def incident_or_404(db, incident_id):
    row = db.execute('SELECT * FROM incidents WHERE id=?', (incident_id,)).fetchone()
    if not row:
        raise HTTPException(404, 'Incident not found')
    return row


def event(db, inc_id, event_type, description):
    db.execute('''INSERT INTO incident_events(incident_id,event_type,description,created_at)
      VALUES(?,?,?,?)''', (inc_id, event_type,description,utc_iso()))


def get_case(inc_id):
    with connection() as db:
        inc = incident_or_404(db, inc_id)
        asset = db.execute('SELECT * FROM assets WHERE id=?',(inc['asset_id'],)).fetchone()
        return {
          'incident':asdict(inc), 'asset':asdict(asset),
          'events':[dict(r) for r in db.execute('''SELECT id,event_type,description,created_at FROM incident_events
                 WHERE incident_id=? ORDER BY id''',(inc_id,))],
          'proposals':[dict(r) for r in db.execute('''SELECT * FROM proposals WHERE incident_id=? ORDER BY created_at DESC''',(inc_id,))],
          'reservations':[dict(r) for r in db.execute('''SELECT * FROM reservations WHERE incident_id=? ORDER BY created_at DESC''',(inc_id,))],
          'approvals':[dict(r) for r in db.execute('''SELECT * FROM approvals WHERE incident_id=? ORDER BY created_at DESC''',(inc_id,))],
          'operations':[dict(r) for r in db.execute('''SELECT * FROM operations WHERE incident_id=? ORDER BY created_at DESC''',(inc_id,))],
          'work_orders':[dict(r) for r in db.execute('''SELECT * FROM work_orders WHERE incident_id=? ORDER BY created_at DESC''',(inc_id,))]
        }


def _unknown(db, inc_id):
    return db.execute("SELECT 1 FROM operations WHERE incident_id=? AND outcome='UNCONFIRMED' LIMIT 1",(inc_id,)).fetchone()


def propose(inc_id, actor_id, note):
    note = note.strip()
    if not 10 <= len(note) <= 600:
        raise HTTPException(422, 'Proposal note must have 10–600 characters')
    with connection() as db, atomic(db):
        inc = incident_or_404(db,inc_id)
        asset = db.execute('SELECT * FROM assets WHERE id=?',(inc['asset_id'],)).fetchone()
        # Planning allowed read-only even during unknown external operation.
        proposal_id = uid('PROP')
        db.execute('''INSERT INTO proposals(id,incident_id,base_version,asset_id,part_no,note,state,created_by,created_at)
          VALUES(?,?,?,?,?,?,'PROPOSED',?,?)''',
          (proposal_id,inc_id,inc['version'],inc['asset_id'],asset['bearing'],note,actor_id,utc_iso()))
        event(db,inc_id,'PROPOSAL',f'Proposal {proposal_id} created for {inc["asset_id"]} / {asset["site"]}, {asset["tank"]}; approval not yet granted.')
        audit(db,actor_id,'PROPOSAL_CREATED','proposal',proposal_id)
    return {'id':proposal_id,'base_version':inc['version'],'asset_id':inc['asset_id'],
            'site':asset['site'],'tank':asset['tank'],'part_no':asset['bearing'],'state':'PROPOSED'}


def approve(inc_id, proposal_id, expected_version, idem_key, actor_id):
    """Atomic, version-bound human approval + local reservation, replay-safe."""
    if not 8 <= len(idem_key) <= 128:
        raise HTTPException(422, 'Idempotency key must be 8–128 characters')
    try:
        with connection() as db, atomic(db):
            existing = db.execute('SELECT * FROM operations WHERE idem_key=?',(idem_key,)).fetchone()
            if existing:
                if existing['incident_id'] != inc_id or existing['target'] != proposal_id or existing['action']!='RESERVE':
                    raise HTTPException(409, 'Idempotency key reused for different action')
                return {'idempotent_replay':True,'operation':dict(existing),'incident':asdict(incident_or_404(db,inc_id))}
            inc = incident_or_404(db,inc_id)
            if _unknown(db, inc_id):
                raise HTTPException(409, 'Unconfirmed operation blocks commitments; reconcile first')
            p = db.execute('SELECT * FROM proposals WHERE id=? AND incident_id=?',(proposal_id,inc_id)).fetchone()
            if not p:
                raise HTTPException(404, 'Proposal not found')
            if p['state'] != 'PROPOSED':
                raise HTTPException(409, 'Proposal is not pending')
            if inc['version'] != expected_version or p['base_version'] != expected_version or p['asset_id'] != inc['asset_id']:
                raise HTTPException(409, 'Stale approval or asset mismatch; re-plan required')
            if db.execute("SELECT id FROM reservations WHERE incident_id=? AND state='ACTIVE'",(inc_id,)).fetchone():
                raise HTTPException(409, 'Active reservation already exists')
            stock = db.execute('SELECT total FROM inventory_stock WHERE part_no=?',(p['part_no'],)).fetchone()
            active_qty = db.execute("SELECT COUNT(*) FROM reservations WHERE part_no=? AND state='ACTIVE'",(p['part_no'],)).fetchone()[0]
            if not stock or active_qty >= stock['total']:
                raise HTTPException(409, 'No simulated part stock available')
            approval_id, reservation_id, operation_id = uid('APR'),uid('RES'),uid('OP')
            payload_hash = hashlib.sha256(json.dumps({
              'incident':inc_id,'version':expected_version,'asset':p['asset_id'],'part':p['part_no'],
              'proposal':p['id'],'approver':actor_id
            },sort_keys=True).encode()).hexdigest()
            db.execute('''INSERT INTO approvals(id,proposal_id,incident_id,approved_by,base_version,payload_hash,created_at)
                VALUES(?,?,?,?,?,?,?)''',(approval_id,proposal_id,inc_id,actor_id,expected_version,payload_hash,utc_iso()))
            db.execute('''INSERT INTO reservations(id,incident_id,asset_id,part_no,state,created_at,approval_id)
                VALUES(?,?,?,?, 'ACTIVE',?,?)''',(reservation_id,inc_id,p['asset_id'],p['part_no'],utc_iso(),approval_id))
            updated = db.execute('UPDATE incidents SET version=version+1 WHERE id=? AND version=?',(inc_id,expected_version)).rowcount
            if updated!=1:
                raise HTTPException(409,'Version changed; no reservation committed')
            db.execute("UPDATE proposals SET state='APPROVED' WHERE id=?",(proposal_id,))
            db.execute('''INSERT INTO operations(id,incident_id,action,outcome,target,idem_key,incident_version,detail,created_at)
                VALUES(?,?,'RESERVE','COMMITTED',?,?,?,?,?)''',
                (operation_id,inc_id,proposal_id,idem_key,expected_version,json.dumps({'reservation_id':reservation_id,'approval_id':approval_id}),utc_iso()))
            event(db,inc_id,'RESERVED',f'Supervisor-approved LOCAL reservation {reservation_id} for {p["asset_id"]} / {p["part_no"]}. No external inventory modified.')
            audit(db,actor_id,'RESERVATION_COMMITTED','reservation',reservation_id,
                  {'approval_id':approval_id,'payload_hash':payload_hash,'version':expected_version})
        return {'idempotent_replay':False,'reservation_id':reservation_id,
                'approval_id':approval_id,'operation_id':operation_id,'version':expected_version+1,'outcome':'COMMITTED'}
    except sqlite3.IntegrityError as exc:
        raise HTTPException(409, 'Reservation uniqueness constraint blocked duplicate') from exc


def correct(inc_id, new_asset_id, expected_version, actor_id):
    """Correct asset, atomically release old LOCAL reservation and invalidate approvals."""
    with connection() as db, atomic(db):
        inc = incident_or_404(db,inc_id)
        if _unknown(db,inc_id):
            raise HTTPException(409,'Unconfirmed operation blocks correction commit; reconcile first')
        if inc['version'] != expected_version:
            raise HTTPException(409,'Stale incident version; reload first')
        asset = db.execute('SELECT * FROM assets WHERE id=?',(new_asset_id,)).fetchone()
        if not asset:
            raise HTTPException(404,'New asset does not exist')
        if new_asset_id == inc['asset_id']:
            raise HTTPException(409,'Asset is unchanged')
        if db.execute("SELECT 1 FROM work_orders WHERE incident_id=? AND status NOT IN ('VERIFIED','CANCELLED') LIMIT 1", (inc_id,)).fetchone():
            raise HTTPException(409, 'Active work order blocks asset correction; resolve or cancel it first')
        old_asset = inc['asset_id']
        res = db.execute("SELECT * FROM reservations WHERE incident_id=? AND state='ACTIVE'",(inc_id,)).fetchone()
        released_id=None
        if res:
            if db.execute("UPDATE reservations SET state='RELEASED',released_at=? WHERE id=? AND state='ACTIVE'",
                         (utc_iso(),res['id'])).rowcount != 1:
                raise HTTPException(409, 'Release could not be confirmed')
            verified=db.execute('SELECT state FROM reservations WHERE id=?',(res['id'],)).fetchone()
            if verified['state'] != 'RELEASED':
                raise HTTPException(409,'Release verification failed')
            released_id = res['id']
            db.execute("UPDATE operations SET outcome='COMPENSATED' WHERE action='RESERVE' AND incident_id=? AND outcome='COMMITTED' AND json_extract(detail,'$.reservation_id')=?",
                       (inc_id, res['id']))
            db.execute('''INSERT INTO operations(id,incident_id,action,outcome,target,idem_key,incident_version,detail,created_at)
                VALUES(?,?,'RELEASE','COMMITTED',?,?,?,?,?)''',
                (uid('OP'),inc_id,res['id'],'release-'+res['id'],expected_version,json.dumps({'reason':'ASSET_CORRECTION','verified':True}),utc_iso()))
            event(db,inc_id,'COMPENSATED',f'Previous LOCAL reservation {res["id"]} released and read-back verified.')
        updated=db.execute('UPDATE incidents SET asset_id=?,version=version+1 WHERE id=? AND version=?',
                           (new_asset_id,inc_id,expected_version)).rowcount
        if updated !=1:
            raise HTTPException(409,'Incident version conflict')
        db.execute("UPDATE proposals SET state='STALE' WHERE incident_id=? AND state='PROPOSED'",(inc_id,))
        event(db,inc_id,'ASSET_CORRECTED',f'Asset corrected {old_asset} → {new_asset_id} ({asset["site"]} / {asset["tank"]}). Old approval does not authorize the replacement.')
        audit(db,actor_id,'ASSET_CORRECTED','incident',inc_id,{'before':old_asset,'after':new_asset_id,'released':released_id})
    return {'incident_id':inc_id,'asset_id':new_asset_id,'version':expected_version+1,
            'released_reservation_id':released_id,'fresh_approval_required':True}


def work_order_create(inc_id, actor_id, assigned_to):
    with connection() as db, atomic(db):
        inc = incident_or_404(db,inc_id)
        if _unknown(db,inc_id):
            raise HTTPException(409,'Unconfirmed operation blocks work orders')
        res=db.execute("SELECT id FROM reservations WHERE incident_id=? AND state='ACTIVE'",(inc_id,)).fetchone()
        if not res:
            raise HTTPException(409,'An approved active reservation is required')
        if db.execute("SELECT id FROM work_orders WHERE incident_id=? AND status NOT IN ('VERIFIED','CANCELLED')",(inc_id,)).fetchone():
            raise HTTPException(409,'An open work order already exists')
        if assigned_to:
            member=db.execute('SELECT id,role FROM users WHERE id=? AND active=1',(assigned_to,)).fetchone()
            if not member or member['role'] not in ('technician','operator'):
                raise HTTPException(422,'Assignee must be an active technician or operator')
        wo_id=uid('WO')
        db.execute('''INSERT INTO work_orders(id,incident_id,asset_id,assigned_to,status,checklist,created_at,updated_at)
          VALUES(?,?,?,?,'OPEN',?,?,?)''', (wo_id,inc_id,inc['asset_id'],assigned_to,
          json.dumps(['Confirm asset identity and site', 'Follow site-approved isolation process',
                      'Record inspected component and evidence','Request supervisor verification']),utc_iso(),utc_iso()))
        event(db,inc_id,'WORK_ORDER_OPEN',f'Work order {wo_id} opened; no dispatch or field actuation executed.')
        audit(db,actor_id,'WORK_ORDER_CREATED','work_order',wo_id)
    return {'id':wo_id,'status':'OPEN'}


def work_order_complete(wo_id, note, actor_id):
    if not 15<=len(note.strip())<=1000:
        raise HTTPException(422,'Completion note must contain 15–1000 characters')
    with connection() as db, atomic(db):
        wo=db.execute('SELECT * FROM work_orders WHERE id=?',(wo_id,)).fetchone()
        if not wo: raise HTTPException(404,'Work order not found')
        if wo['status']!='OPEN':raise HTTPException(409,'Work order is not open')
        if wo['assigned_to'] and actor_id!=wo['assigned_to']:
            raise HTTPException(403,'Only assigned worker may submit completion evidence')
        db.execute("UPDATE work_orders SET status='AWAITING_VERIFICATION',completion_note=?,submitted_by=?,updated_at=? WHERE id=?",
                   (note.strip(),actor_id,utc_iso(),wo_id))
        event(db,wo['incident_id'],'WORK_ORDER_SUBMITTED',f'Work order {wo_id} evidence submitted; awaiting supervisor verification.')
        audit(db,actor_id,'WORK_ORDER_SUBMITTED','work_order',wo_id)
    return {'id':wo_id,'status':'AWAITING_VERIFICATION'}


def work_order_verify(wo_id, actor_id):
    with connection() as db, atomic(db):
        wo=db.execute('SELECT * FROM work_orders WHERE id=?',(wo_id,)).fetchone()
        if not wo: raise HTTPException(404,'Work order not found')
        if wo['status']!='AWAITING_VERIFICATION':raise HTTPException(409,'Work order not ready for verification')
        if wo['submitted_by'] == actor_id:
            raise HTTPException(403,'Independent verification required; submitter cannot verify their own work')
        db.execute("UPDATE work_orders SET status='VERIFIED',verified_by=?,updated_at=? WHERE id=?",
                   (actor_id,utc_iso(),wo_id))
        event(db,wo['incident_id'],'WORK_ORDER_VERIFIED',f'Supervisor verified completion record for work order {wo_id}.')
        audit(db,actor_id,'WORK_ORDER_VERIFIED','work_order',wo_id)
    return {'id':wo_id,'status':'VERIFIED'}


def simulate_unconfirmed(inc_id, actor_id):
    """Fault-lab-only unknown outcome. NO external operation is attempted."""
    with connection() as db, atomic(db):
        inc=incident_or_404(db,inc_id)
        if _unknown(db,inc_id):
            raise HTTPException(409,'Unknown operation already active')
        if db.execute("SELECT 1 FROM reservations WHERE incident_id=? AND state='ACTIVE'",(inc_id,)).fetchone():
            raise HTTPException(409,'Cannot simulate unknown state with active reservation')
        asset=db.execute('SELECT * FROM assets WHERE id=?',(inc['asset_id'],)).fetchone()
        operation_id=uid('SIM')
        db.execute('''INSERT INTO operations(id,incident_id,action,outcome,target,idem_key,incident_version,detail,created_at)
                     VALUES(?,?,'SIMULATED_EXTERNAL_COMMIT','UNCONFIRMED',?,?,?,?,?)''',
                   (operation_id,inc_id,asset['bearing'],
                    f'fault-lab-{operation_id}',inc['version'],
                    json.dumps({'simulation':True,'no_request_sent':True}),utc_iso()))
        event(db,inc_id,'SIMULATED_UNCONFIRMED',
              'Fault lab: simulated an unknown external result. No vendor request was made. Commit operations are blocked.')
        audit(db,actor_id,'FAULT_LAB_UNCONFIRMED','operation',operation_id)
    return {'operation_id':operation_id,'outcome':'UNCONFIRMED','external_action_performed':False}


def reconcile_simulation(inc_id, operation_id, actor_id):
    """Cancel a simulated unknown after confirming no local reservation exists."""
    with connection() as db, atomic(db):
        inc=incident_or_404(db,inc_id)
        op=db.execute('SELECT * FROM operations WHERE id=? AND incident_id=?',(operation_id,inc_id)).fetchone()
        if not op or op['action']!='SIMULATED_EXTERNAL_COMMIT':
            raise HTTPException(404,'Fault lab operation not found')
        if op['outcome']!='UNCONFIRMED':
            raise HTTPException(409,'Operation already reconciled')
        if db.execute("SELECT 1 FROM reservations WHERE incident_id=? AND state='ACTIVE'",(inc_id,)).fetchone():
            raise HTTPException(409,'Unexpected live reservation; escalate')
        db.execute("UPDATE operations SET outcome='CANCELLED' WHERE id=? AND outcome='UNCONFIRMED'",(operation_id,))
        event(db,inc_id,'SIMULATED_RECONCILED','Fault lab unknown marked CANCELLED after verifying no local reservation; no real external system consulted.')
        audit(db,actor_id,'FAULT_LAB_RECONCILED','operation',operation_id)
    return {'operation_id':operation_id,'outcome':'CANCELLED','verified_local_only':True}
