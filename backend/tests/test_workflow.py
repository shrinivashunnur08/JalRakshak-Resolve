from uuid import uuid4
from conftest import auth,incident
from app.db import connection

def post(client,route,headers,body):
    return client.post(route,headers=headers,json=body)

def test_correction_releases_and_requires_new_approval(client):
    inc,_=incident(client)
    h=auth(client,'supervisor')
    p=post(client,f'/api/incidents/{inc}/proposals',h,{'note':'Reserve P-02 bearing after confirming asset registry'})
    assert p.status_code==201,p.text
    assert p.json()['part_no']=='BR-6205'
    first=post(client,f'/api/incidents/{inc}/approve',h,{'proposal_id':p.json()['id'],'expected_version':1,'idempotency_key':'reserve-2-'+str(uuid4())})
    assert first.status_code==200,first.text
    assert first.json()['outcome']=='COMMITTED' and first.json()['version']==2
    prior=first.json()['reservation_id']
    correction=post(client,f'/api/incidents/{inc}/correct',h,{'new_asset_id':'P-03','expected_version':2})
    assert correction.status_code==200,correction.text
    assert correction.json()['released_reservation_id']==prior
    assert correction.json()['fresh_approval_required'] is True
    detail=client.get(f'/api/incidents/{inc}').json()
    assert detail['incident']['asset_id']=='P-03' and detail['incident']['version']==3
    assert not any(r['state']=='ACTIVE' for r in detail['reservations'])
    assert any(r['state']=='RELEASED' and r['id']==prior for r in detail['reservations'])
    assert any(op['outcome']=='COMPENSATED' for op in detail['operations'])
    assert post(client,f'/api/incidents/{inc}/approve',h,{'proposal_id':p.json()['id'],'expected_version':1,'idempotency_key':'reserve-stale-'+str(uuid4())}).status_code==409
    replacement=post(client,f'/api/incidents/{inc}/proposals',h,{'note':'New Pump 3 proposal for East Works Tank B'})
    assert replacement.status_code==201 and replacement.json()['part_no']=='BR-6307'
    confirm=post(client,f'/api/incidents/{inc}/approve',h,{'proposal_id':replacement.json()['id'],'expected_version':3,'idempotency_key':'reserve-3-'+str(uuid4())})
    assert confirm.status_code==200
    assert client.get('/api/inventory').json()['inventory_kind']=='SIMULATED_LOCAL_ONLY'

def test_idempotent_approval(client):
    inc,_=incident(client)
    h=auth(client,'supervisor')
    p=post(client,f'/api/incidents/{inc}/proposals',h,{'note':'Bearing reserve pending human confirmation'}).json()
    body={'proposal_id':p['id'],'expected_version':1,'idempotency_key':'unique-request-'+str(uuid4())}
    first=post(client,f'/api/incidents/{inc}/approve',h,body)
    second=post(client,f'/api/incidents/{inc}/approve',h,body)
    assert first.status_code==200 and second.status_code==200
    assert second.json()['idempotent_replay'] is True
    reservations=client.get(f'/api/incidents/{inc}').json()['reservations']
    assert len([x for x in reservations if x['state']=='ACTIVE'])==1

def test_stale_version_rollback(client):
    inc,_=incident(client)
    h=auth(client,'supervisor')
    p=post(client,f'/api/incidents/{inc}/proposals',h,{'note':'Inspect bearing, pending approval'}).json()
    r=post(client,f'/api/incidents/{inc}/approve',h,{'proposal_id':p['id'],'expected_version':99,'idempotency_key':'unique-request-'+str(uuid4())})
    assert r.status_code==409
    assert client.get(f'/api/incidents/{inc}').json()['reservations']==[]

def test_operator_cannot_approve(client):
    inc,h=incident(client)
    p=post(client,f'/api/incidents/{inc}/proposals',h,{'note':'Proposal for bearing inspection'}).json()
    r=post(client,f'/api/incidents/{inc}/approve',h,{'proposal_id':p['id'],'expected_version':1,'idempotency_key':'approve-denied-'+str(uuid4())})
    assert r.status_code==403

def test_workorder_requires_reservation(client):
    inc,_=incident(client)
    h=auth(client,'supervisor')
    assert post(client,f'/api/incidents/{inc}/work-orders',h,{'assigned_to':None}).status_code==409

def test_workorder_evidence_verification(client):
    inc,_=incident(client)
    h=auth(client,'supervisor')
    p=post(client,f'/api/incidents/{inc}/proposals',h,{'note':'Local stock proposal with supervisor approval'}).json()
    assert post(client,f'/api/incidents/{inc}/approve',h,{'proposal_id':p['id'],'expected_version':1,'idempotency_key':'reserve-'+str(uuid4())}).status_code==200
    order=post(client,f'/api/incidents/{inc}/work-orders',h,{'assigned_to':None})
    assert order.status_code==201
    assert post(client,f'/api/incidents/{inc}/correct',h,{'new_asset_id':'P-03','expected_version':2}).status_code==409
    # Different identity submits field evidence; supervisor independently verifies.
    operator_headers=auth(client,'operator')
    submit=post(client,f"/api/work-orders/{order.json()['id']}/submit",operator_headers,{'evidence_note':'Inspected the fictional asset and recorded the observed vibration.'})
    assert submit.status_code==200
    same_actor=post(client,f"/api/work-orders/{order.json()['id']}/verify",operator_headers,{})
    assert same_actor.status_code==403
    h=auth(client,'supervisor')
    verified=post(client,f"/api/work-orders/{order.json()['id']}/verify",h,{})
    assert verified.status_code==200
    assert verified.json()['status']=='VERIFIED'
    # Historical work order stays bound to the pump that was actually reserved.
    correction=post(client,f'/api/incidents/{inc}/correct',h,{'new_asset_id':'P-03','expected_version':2})
    assert correction.status_code==200
    orders=client.get('/api/work-orders').json()['work_orders']
    assert orders[0]['asset_id']=='P-02'

def test_simulated_unknown_blocks_approval_until_reconciled(client):
    inc,_=incident(client)
    h=auth(client,'supervisor')
    prop=post(client,f'/api/incidents/{inc}/proposals',h,{'note':'Prepare tentative bearing proposal'}).json()
    fault=post(client,f'/api/dev/incidents/{inc}/inject-unknown',h,{} )
    assert fault.status_code==200,fault.text
    assert fault.json()['outcome']=='UNCONFIRMED'
    assert fault.json()['external_action_performed'] is False
    # C10: read-only planning is permitted but commitment is blocked.
    assert post(client,f'/api/incidents/{inc}/proposals',h,{'note':'Read-only proposal can still be recorded'}).status_code==201
    denied=post(client,f'/api/incidents/{inc}/approve',h,{'proposal_id':prop['id'],'expected_version':1,'idempotency_key':'unknown-key-'+str(uuid4())})
    assert denied.status_code==409
    r=post(client,f"/api/dev/incidents/{inc}/reconcile/{fault.json()['operation_id']}",h,{})
    assert r.status_code==200 and r.json()['outcome']=='CANCELLED'
    approved=post(client,f'/api/incidents/{inc}/approve',h,{'proposal_id':prop['id'],'expected_version':1,'idempotency_key':'reconciled-key-'+str(uuid4())})
    assert approved.status_code==200
