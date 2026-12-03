"""Local preventive maintenance tracking. No real dispatch or pump action."""
import json
from datetime import date, timedelta
from uuid import uuid4
from fastapi import HTTPException
from .auth import audit, utc_iso
from .db import atomic, connection


def uid():
    return 'PM-' + uuid4().hex[:16].upper()


def valid_day(value):
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise HTTPException(422, 'Expected YYYY-MM-DD due date') from exc


def overview():
    today = date.today().isoformat()
    with connection() as db:
        plans = [dict(r) for r in db.execute('''
            SELECT p.*, u.username AS assignee_username
            FROM preventive_plans p LEFT JOIN users u ON p.assigned_to=u.id
            ORDER BY p.next_due,p.id
        ''')]
        visits = [dict(r) for r in db.execute('''
            SELECT v.*, u.username AS assignee_username
            FROM preventive_visits v LEFT JOIN users u ON v.assigned_to=u.id
            ORDER BY v.created_at DESC,v.id DESC LIMIT 100
        ''')]
        workers = [dict(r) for r in db.execute('''
            SELECT id,username,role FROM users WHERE active=1
            AND role IN ('operator','technician') ORDER BY username
        ''')]
    for plan in plans:
        plan['checklist'] = json.loads(plan['checklist'])
        plan['due_now'] = bool(plan['active'] and plan['next_due'] <= today)
    return {'today':today,'plans':plans,'visits':visits,'eligible_workers':workers,
            'data_kind':'FICTIONAL_LOCAL_MAINTENANCE_NO_DISPATCH'}


def create_plan(asset_id, cadence_days, next_due, checklist, assigned_to, actor_id):
    valid_day(next_due)
    steps = [x.strip() for x in checklist]
    if not 1 <= len(steps) <= 12 or any(not 5 <= len(s) <= 180 for s in steps):
        raise HTTPException(422, '1–12 checklist steps, each 5–180 characters')
    plan_id = uid()
    now = utc_iso()
    with connection() as db, atomic(db):
        if not db.execute('SELECT 1 FROM assets WHERE id=?',(asset_id,)).fetchone():
            raise HTTPException(404, 'Asset not found')
        if assigned_to:
            found = db.execute('''SELECT id FROM users WHERE id=? AND active=1
                AND role IN ('operator','technician')''',(assigned_to,)).fetchone()
            if not found:
                raise HTTPException(422,'Assignee must be an active operator or technician')
        db.execute('''INSERT INTO preventive_plans
            (id,asset_id,cadence_days,next_due,checklist,assigned_to,created_by,created_at)
            VALUES(?,?,?,?,?,?,?,?)''',
            (plan_id,asset_id,cadence_days,next_due,json.dumps(steps),assigned_to,actor_id,now))
        audit(db,actor_id,'PREVENTIVE_PLAN_CREATED','preventive_plan',plan_id)
    return {'id':plan_id,'asset_id':asset_id,'next_due':next_due,'cadence_days':cadence_days}


def issue_visit(plan_id, actor_id):
    with connection() as db, atomic(db):
        plan = db.execute('SELECT * FROM preventive_plans WHERE id=?',(plan_id,)).fetchone()
        if not plan:
            raise HTTPException(404,'Plan not found')
        if not plan['active']:
            raise HTTPException(409,'Plan is inactive')
        due = valid_day(plan['next_due'])
        if due > date.today():
            raise HTTPException(409,'Plan is not yet due')
        if db.execute('SELECT id FROM preventive_visits WHERE plan_id=? AND due_date=?',
                      (plan_id,plan['next_due'])).fetchone():
            raise HTTPException(409,'A visit already exists for this due date')
        visit_id = uid()
        now = utc_iso()
        db.execute('''INSERT INTO preventive_visits
            (id,plan_id,asset_id,due_date,status,assigned_to,created_at,updated_at)
            VALUES(?,?,?,?,'ISSUED',?,?,?)''',
            (visit_id,plan_id,plan['asset_id'],plan['next_due'],plan['assigned_to'],now,now))
        new_due = (due + timedelta(days=plan['cadence_days'])).isoformat()
        db.execute('UPDATE preventive_plans SET next_due=? WHERE id=?',(new_due,plan_id))
        audit(db,actor_id,'PREVENTIVE_VISIT_ISSUED','preventive_visit',visit_id)
    return {'id':visit_id,'status':'ISSUED','asset_id':plan['asset_id'],
            'due_date':plan['next_due'],'next_due':new_due}


def submit_visit(visit_id, evidence_note, handover_note, actor_id):
    evidence_note = evidence_note.strip()
    handover_note = handover_note.strip()
    if not 20 <= len(evidence_note) <= 1500:
        raise HTTPException(422,'Evidence note must have 20–1500 characters')
    if len(handover_note) > 600:
        raise HTTPException(422,'Handover note is too long')
    with connection() as db, atomic(db):
        visit = db.execute('SELECT * FROM preventive_visits WHERE id=?',(visit_id,)).fetchone()
        if not visit:
            raise HTTPException(404,'Visit not found')
        if visit['status'] != 'ISSUED':
            raise HTTPException(409,'Visit cannot be submitted in this state')
        if visit['assigned_to'] and visit['assigned_to'] != actor_id:
            raise HTTPException(403,'Only the assigned worker can submit this visit')
        updated = db.execute('''UPDATE preventive_visits SET status='SUBMITTED',
            evidence_note=?,handover_note=?,submitted_by=?,updated_at=?
            WHERE id=? AND status='ISSUED' ''',
            (evidence_note,handover_note,actor_id,utc_iso(),visit_id)).rowcount
        if updated != 1:
            raise HTTPException(409,'Visit status changed')
        audit(db,actor_id,'PREVENTIVE_VISIT_SUBMITTED','preventive_visit',visit_id)
    return {'id':visit_id,'status':'SUBMITTED','verification_required':True}


def verify_visit(visit_id, actor_id):
    with connection() as db, atomic(db):
        visit = db.execute('SELECT * FROM preventive_visits WHERE id=?',(visit_id,)).fetchone()
        if not visit:
            raise HTTPException(404,'Visit not found')
        if visit['status'] != 'SUBMITTED':
            raise HTTPException(409,'Visit must be submitted before verification')
        if visit['submitted_by'] == actor_id:
            raise HTTPException(403,'Independent verification required')
        updated = db.execute('''UPDATE preventive_visits SET status='VERIFIED',verified_by=?,updated_at=?
            WHERE id=? AND status='SUBMITTED' ''',(actor_id,utc_iso(),visit_id)).rowcount
        if updated != 1:
            raise HTTPException(409,'Visit status changed')
        audit(db,actor_id,'PREVENTIVE_VISIT_VERIFIED','preventive_visit',visit_id)
    return {'id':visit_id,'status':'VERIFIED','verified_by':actor_id}
