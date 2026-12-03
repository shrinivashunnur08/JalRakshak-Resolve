from conftest import issue_op,ack_op,approve_op,issue_corr,ack_corr,confirm_corr,challenge_code
"""Security regression: every consequential gateway path must derive demo identity on the server."""
import pytest
from fastapi.testclient import TestClient
from server.app import app
from server.external import app as mock_app
from server import engine
from server.live import ALLOWED_TOOLS, execute_tool
from server.auth import Principal
from server.common import DomainError
from server.policy import POLICIES
from conftest import OPERATOR,SUPERVISOR


def sign_in(c,role='operator'):
    return c.post('/api/login',json={'username':role,'pin':'246810' if role=='operator' else '135790'})


def test_every_mutating_gateway_route_requires_server_session(env):
    with TestClient(app) as c:
        for route in app.routes:
            path=getattr(route,'path','')
            methods=getattr(route,'methods',set()) or set()
            if not path.startswith('/api/') or path=='/api/login':continue
            if not (set(methods)&{'POST','PUT','PATCH','DELETE'}):continue
            example=path.replace('{i}','INC-FAKE').replace('{opid}','OP-FAKE').replace('{cid}','COR-FAKE')
            for method in (set(methods)&{'POST','PUT','PATCH','DELETE'}):
                r=c.request(method,example,json={})
                assert r.status_code==401,(method,example,r.status_code,r.text)


def test_gateway_read_data_requires_session_and_session_cookie_is_httponly(env):
    with TestClient(app) as c:
        assert c.get('/api/bootstrap').status_code==401
        result=sign_in(c)
        assert result.status_code==200
        cookie=result.headers.get('set-cookie','').lower()
        assert 'httponly' in cookie and 'samesite=strict' in cookie
        assert c.get('/api/bootstrap').status_code==200
        assert c.post('/api/logout').status_code==200
        assert c.get('/api/bootstrap').status_code==401


def test_role_string_cannot_escalate_operator(env):
    with TestClient(app) as c:
        sign_in(c)
        i=c.post('/api/incidents',json={'asset_id':'P2','symptoms':'Pump 2 trip ho raha hai'}).json()['incident_id']
        wo=c.post(f'/api/incidents/{i}/proposals',json={'kind':'WORKORDER','description':'Qualified inspection'}).json()['operation_id']
        code=challenge_code(c.post(f'/api/operations/{wo}/readback').json()['text'])
        c.post(f'/api/operations/{wo}/readback-ack',json={'interrupted':False,'code':code})
        r=c.post(f'/api/operations/{wo}/approve',json={'role':'supervisor','confirmation':'CONFIRM '+wo+' '+code})
        assert r.status_code in (403,422)
        assert engine.get_op(wo)['state']=='AWAITING_APPROVAL'
        sign_in(c,'supervisor')
        supervisor_code=challenge_code(c.post(f'/api/operations/{wo}/readback').json()['text'])
        assert c.post(f'/api/operations/{wo}/readback-ack',json={'interrupted':False,'code':supervisor_code}).status_code==200
        assert c.post(f'/api/operations/{wo}/approve',json={'confirmation':'CONFIRM '+wo+' '+supervisor_code}).status_code==200
        assert c.post(f'/api/operations/{wo}/execute',json={'fault':'none'}).status_code==200


def test_direct_engine_credential_spoof_fails(env):
    i=engine.new_incident('P2','Trip and vibration');op=engine.propose(i,'RESERVE','BR-6205')
    issue_op(op);ack_op(op)
    for invalid in ('supervisor','operator',None,{'role':'supervisor'}):
        with pytest.raises(DomainError): approve_op(op,invalid,'CONFIRM '+op)
        with pytest.raises(DomainError): engine.execute(op,principal=invalid)
        with pytest.raises(DomainError): engine.compensate(op,invalid)
        with pytest.raises(DomainError): engine.resolve_held(op,'release_parent',invalid,'Detailed human attestation of a resolved dependency')
    approve_op(op,OPERATOR,'CONFIRM '+op)
    assert engine.execute(op,principal=OPERATOR)['state']=='COMMITTED'


def test_tool_allowlist_exactly_and_safe_correction(env):
    assert ALLOWED_TOOLS=={'resolve_asset','open_incident','investigate_incident','draft_reservation','correct_incident'}
    for denied in ('approve','confirm_correction','compensate','execute','resolve_held'):
        result=execute_tool(denied,{},OPERATOR)
        assert result['error']=='Tool not allowlisted'
    i=engine.new_incident('P2','Pump 2 vibration')
    result=execute_tool('correct_incident',{'incident_id':i,'asset_id':'P3'},OPERATOR)
    assert result['state']=='PENDING'
    assert engine.get_incident(i)['incident']['asset_id']=='P2'


def test_mock_service_rejects_direct_browser_or_anonymous_calls(env):
    # Separate source-of-truth service cannot be directly mutated without its server-only token.
    with TestClient(mock_app) as c:
        assert c.get('/health').status_code==200
        assert c.get('/state').status_code==403
        assert c.post('/reserve',json={'key':'attack','incident_id':'INC','part_id':'BR-6205','qty':1,'payload_hash':'x'}).status_code==403


def test_policy_matrix_has_testable_tiers(env):
    assert set(POLICIES)=={'RESERVE','WORKORDER','NOTIFY'}
    for kind,pol in POLICIES.items():
        assert pol.creator_tier in (2,3)
        assert pol.recovery_tier in (2,3)
        assert pol.supervisor_required == (pol.recovery_tier==3)
    assert POLICIES['RESERVE'].reversible
    assert not POLICIES['NOTIFY'].reversible


def test_cross_origin_state_change_denied(env):
    with TestClient(app) as c:
        r=c.post('/api/login',headers={'Origin':'https://foreign.example'},json={'username':'operator','pin':'246810'})
        assert r.status_code==403


def test_websocket_denies_unauthenticated_connection(env):
    with TestClient(app) as c:
        with c.websocket_connect('/ws/live') as ws:
            assert ws.receive_json()['type']=='error'
