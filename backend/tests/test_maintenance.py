from datetime import date, timedelta
from conftest import auth
from app.db import connection


def plan(client, assigned_to=None, offset=0):
    h = auth(client,'supervisor')
    body = {'asset_id':'P-02','cadence_days':30,
            'next_due':(date.today()+timedelta(days=offset)).isoformat(),
            'checklist':['Check instrument vibration reading','Inspect bearings with authorized staff'],
            'assigned_to':assigned_to}
    r=client.post('/api/maintenance/plans',headers=h,json=body)
    assert r.status_code==201,r.text
    return r.json()['id'],h


def test_maintenance_read_requires_login(client):
    assert client.get('/api/maintenance').status_code==401


def test_operator_cannot_plan(client):
    h=auth(client,'operator')
    r=client.post('/api/maintenance/plans',headers=h,json={
        'asset_id':'P-02','cadence_days':30,'next_due':date.today().isoformat(),
        'checklist':['Inspect pump housing carefully'],'assigned_to':None})
    assert r.status_code==403


def test_plan_and_issue_due_visit(client):
    pid,h=plan(client)
    r=client.post('/api/maintenance/plans/'+pid+'/issue',headers=h)
    assert r.status_code==200,r.text
    assert r.json()['status']=='ISSUED'
    ov=client.get('/api/maintenance').json()
    assert len(ov['plans'])==1 and len(ov['visits'])==1
    assert ov['plans'][0]['due_now'] is False


def test_future_visit_may_not_issue(client):
    pid,h=plan(client,offset=30)
    assert client.post('/api/maintenance/plans/'+pid+'/issue',headers=h).status_code==409


def test_technician_submits_supervisor_verifies(client):
    with connection() as db:
        technician=db.execute("SELECT id FROM users WHERE username='technician01'").fetchone()['id']
    pid,h=plan(client,assigned_to=technician)
    vid=client.post('/api/maintenance/plans/'+pid+'/issue',headers=h).json()['id']
    tech=auth(client,'technician')
    r=client.post('/api/maintenance/visits/'+vid+'/submit',headers=tech,json={
        'evidence_note':'Observed vibration sample and recorded inspection details in fictional test.',
        'handover_note':'Supervisor to review readings.'})
    assert r.status_code==200,r.text
    assert r.json()['verification_required'] is True
    assert client.post('/api/maintenance/visits/'+vid+'/verify',headers=tech).status_code==403
    h=auth(client,'supervisor')
    v=client.post('/api/maintenance/visits/'+vid+'/verify',headers=h)
    assert v.status_code==200 and v.json()['status']=='VERIFIED'
    assert client.post('/api/maintenance/visits/'+vid+'/verify',headers=h).status_code==409


def test_unassigned_worker_requires_review_and_no_auto_complete(client):
    pid,h=plan(client)
    vid=client.post('/api/maintenance/plans/'+pid+'/issue',headers=h).json()['id']
    result=client.get('/api/maintenance').json()['visits'][0]
    assert result['status']=='ISSUED'
    assert result['verified_by'] is None
    assert client.post('/api/maintenance/visits/'+vid+'/verify',headers=h).status_code==409


def test_assignee_restriction(client):
    with connection() as db:
        technician=db.execute("SELECT id FROM users WHERE username='technician01'").fetchone()['id']
    pid,h=plan(client,assigned_to=technician)
    vid=client.post('/api/maintenance/plans/'+pid+'/issue',headers=h).json()['id']
    operator=auth(client,'operator')
    r=client.post('/api/maintenance/visits/'+vid+'/submit',headers=operator,json={
        'evidence_note':'Field observation submitted by nonassigned operator for test.',
        'handover_note':''})
    assert r.status_code==403


def test_invalid_checklist_rejected(client):
    h=auth(client,'supervisor')
    r=client.post('/api/maintenance/plans',headers=h,json={
        'asset_id':'P-02','cadence_days':30,'next_due':date.today().isoformat(),
        'checklist':['bad'],'assigned_to':None})
    assert r.status_code==422
