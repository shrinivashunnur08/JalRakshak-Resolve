from conftest import issue_op,ack_op,approve_op,issue_corr,ack_corr,confirm_corr,challenge_code
from fastapi.testclient import TestClient
from server import engine
from server.app import app
from server.common import open_db
from conftest import OPERATOR, SUPERVISOR

def test_gateway_health_bootstrap_html_and_asset(env):
    with TestClient(app) as c:
        assert c.post('/api/login',json={'username':'operator','pin':'246810'}).status_code==200
        assert c.get('/').status_code==200
        assert b'JalRakshak' in c.get('/').content
        assert c.get('/assets/app.js').status_code==200
        boot=c.get('/api/bootstrap')
        assert boot.status_code==200
        assert len(boot.json()['assets'])==3
        assert len(boot.json()['network']['villages'])==4
        assert boot.json()['config']['simulated'] is True


def test_gateway_real_proposal_approve_commit_reconcile(env):
    with TestClient(app) as c:
        assert c.post('/api/login',json={'username':'operator','pin':'246810'}).status_code==200
        i=c.post('/api/incidents',json={'asset_id':'P2','symptoms':'Pump 2 baar-baar trip ho raha hai'}).json()['incident_id']
        analysis=c.get('/api/incidents/'+i+'/reasoning?gemini=false').json()
        assert analysis['mode']=='OFFLINE_RULE_PREVIEW'
        assert any(x['id']=='MAN-P02-4.2' for x in analysis['sources'])
        op=c.post(f'/api/incidents/{i}/proposals',json={'kind':'RESERVE','part_id':'BR-6205','qty':1}).json()['operation_id']
        display=c.post(f'/api/operations/{op}/readback').json()['text']
        assert 'Tank A feed' in display
        code=challenge_code(display)
        assert c.post(f'/api/operations/{op}/readback-ack',json={'interrupted':False,'code':code}).status_code==200
        assert c.post(f'/api/operations/{op}/approve',json={'confirmation':'CONFIRM '+op+' '+code}).status_code==200
        assert c.post(f'/api/operations/{op}/execute',json={'fault':'drop'}).json()['state']=='UNCONFIRMED'
        corr=c.post(f'/api/incidents/{i}/correct',json={'asset_id':'P3'}).json()['correction_id']
        cd=challenge_code(c.post(f'/api/corrections/{corr}/readback').json()['text'])
        assert c.post(f'/api/corrections/{corr}/readback-ack',json={'interrupted':False,'code':cd}).status_code==200
        assert c.post(f'/api/corrections/{corr}/confirm',json={'confirmation':'CONFIRM '+corr+' '+cd}).status_code==200
        assert c.post(f'/api/operations/{op}/reconcile').json()['state']=='COMPENSATED'
        assert c.get('/api/audit').json()['verification']['valid']
        assert c.get('/api/export').status_code==200


def test_uncertain_deadline_escalates_not_cancelled(env):
    i=engine.new_incident('P2','Trip and vibration');op=engine.propose(i,'RESERVE','BR-6205')
    issue_op(op);ack_op(op);approve_op(op,OPERATOR,'CONFIRM '+op)
    assert engine.execute(op,'drop',principal=OPERATOR)['state']=='UNCONFIRMED'
    with open_db(env['db'],True) as db:
        db.execute("UPDATE operation SET updated_at='2026-01-01T00:00:00+00:00' WHERE id=?",(op,))
    ids=engine.sweep_reconciliation_deadlines(unknown_age_s=1)
    assert op in ids
    assert engine.get_op(op)['state']=='ESCALATED'
    # A late committed result can still be verified after escalation.
    assert engine.reconcile(op)['state']=='COMMITTED'


def test_live_ws_refuses_missing_credential(env,monkeypatch):
    monkeypatch.delenv('GEMINI_API_KEY',raising=False)
    monkeypatch.delenv('GOOGLE_GENAI_USE_VERTEXAI',raising=False)
    with TestClient(app) as c:
        assert c.post('/api/login',json={'username':'operator','pin':'246810'}).status_code==200
        with c.websocket_connect('/ws/live') as ws:
            msg=ws.receive_json()
            assert msg['type']=='error'
            assert 'credentials' in msg['message']
