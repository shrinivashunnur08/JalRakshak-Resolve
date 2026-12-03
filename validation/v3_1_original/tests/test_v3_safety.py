"""v3 hardening: one-time read-back, server sessions, AI decision gates."""
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
import pytest
from server import engine, reasoning
from server.app import app
from server.auth import Principal
from server.common import DomainError,open_db
from server.live import execute_tool, ALLOWED_TOOLS
from conftest import OPERATOR, SUPERVISOR, challenge_code


def incident():
    return engine.new_incident('P2','Pump 2 vibration high, trip repeatedly')


def op():
    case=incident()
    return case, engine.propose(case,'RESERVE','BR-6205')


def test_operation_wrong_challenge_does_not_acknowledge(env):
    _,oid=op()
    text=engine.issue_readback(oid,OPERATOR)
    real=challenge_code(text)
    with pytest.raises(DomainError):
        engine.acknowledge_readback(oid,OPERATOR,code='DEADBEEF')
    assert not engine.get_op(oid)['readback_ack']
    engine.acknowledge_readback(oid,OPERATOR,code=real)
    with pytest.raises(DomainError):
        engine.approve(oid,OPERATOR,'CONFIRM '+oid)
    assert engine.approve(oid,OPERATOR,'CONFIRM '+oid+' '+real)


def test_readback_rotated_code_invalidates_old_code(env):
    _,oid=op()
    code1=challenge_code(engine.issue_readback(oid,OPERATOR))
    code2=challenge_code(engine.issue_readback(oid,OPERATOR))
    assert code1!=code2
    with pytest.raises(DomainError):engine.acknowledge_readback(oid,OPERATOR,code=code1)
    engine.acknowledge_readback(oid,OPERATOR,code=code2)
    engine.approve(oid,OPERATOR,'CONFIRM '+oid+' '+code2)


def test_operation_expired_code_cannot_approve(env):
    _,oid=op()
    code=challenge_code(engine.issue_readback(oid,OPERATOR))
    with open_db(env['db'],True) as db:
        db.execute("UPDATE readback_challenge SET expires_at=? WHERE entity_type='operation' AND entity_id=?",((datetime.now(timezone.utc)-timedelta(minutes=2)).isoformat(),oid))
    with pytest.raises(DomainError):engine.acknowledge_readback(oid,OPERATOR,code=code)
    with pytest.raises(DomainError):engine.approve(oid,OPERATOR,'CONFIRM '+oid+' '+code)


def test_operation_confirmation_code_is_single_use_and_redacted(env):
    case,oid=op()
    code=challenge_code(engine.issue_readback(oid,OPERATOR))
    engine.acknowledge_readback(oid,OPERATOR,code=code)
    engine.approve(oid,OPERATOR,'CONFIRM '+oid+' '+code)
    assert 'REDACTED' in engine.get_incident(case)['operations'][0]['approval']['confirmed_text']
    serialized=str(engine.get_incident(case))+str(engine.audit_export())
    assert code not in serialized
    with pytest.raises(DomainError):engine.approve(oid,OPERATOR,'CONFIRM '+oid+' '+code)


def test_readback_bound_to_auth_session(env):
    _,oid=op()
    code=challenge_code(engine.issue_readback(oid,OPERATOR))
    other=Principal('operator','operator','other-session')
    with pytest.raises(DomainError):engine.acknowledge_readback(oid,other,code=code)
    engine.acknowledge_readback(oid,OPERATOR,code=code)
    with pytest.raises(DomainError):engine.approve(oid,other,'CONFIRM '+oid+' '+code)


def test_interruption_prevents_approval_even_with_correct_code(env):
    _,oid=op()
    code=challenge_code(engine.issue_readback(oid,OPERATOR))
    engine.acknowledge_readback(oid,OPERATOR,code=code,interrupted=True)
    with pytest.raises(DomainError):engine.approve(oid,OPERATOR,'CONFIRM '+oid+' '+code)


def test_correction_wrong_code_cannot_change_asset_or_release_part(env):
    case,oid=op()
    code=challenge_code(engine.issue_readback(oid,OPERATOR))
    engine.acknowledge_readback(oid,OPERATOR,code=code)
    engine.approve(oid,OPERATOR,'CONFIRM '+oid+' '+code)
    engine.execute(oid,principal=OPERATOR)
    cid=engine.begin_correction(case,'P3',OPERATOR)['correction_id']
    correction_code=challenge_code(engine.issue_correction_readback(cid,OPERATOR)['text'])
    with pytest.raises(DomainError):engine.acknowledge_correction_readback(cid,OPERATOR,code='FFFFFFFF')
    assert engine.get_incident(case)['incident']['asset_id']=='P2'
    assert engine.get_op(oid)['state']=='COMMITTED'
    engine.acknowledge_correction_readback(cid,OPERATOR,code=correction_code)
    with pytest.raises(DomainError):engine.confirm_correction(cid,OPERATOR,'haan nahi')
    assert engine.get_incident(case)['incident']['asset_id']=='P2'


def test_correction_code_expired_blocks_commit_and_keeps_hold(env):
    case,_=op()
    cid=engine.begin_correction(case,'P3',OPERATOR)['correction_id']
    code=challenge_code(engine.issue_correction_readback(cid,OPERATOR)['text'])
    with open_db(env['db'],True) as db:
        db.execute("UPDATE readback_challenge SET expires_at=? WHERE entity_type='correction' AND entity_id=?",((datetime.now(timezone.utc)-timedelta(minutes=2)).isoformat(),cid))
    with pytest.raises(DomainError):engine.acknowledge_correction_readback(cid,OPERATOR,code=code)
    assert engine.get_incident(case)['corrections'][0]['hold_active']==1


def test_correction_server_confirmation_change_and_verified_recovery(env):
    case,oid=op()
    code=challenge_code(engine.issue_readback(oid,OPERATOR))
    engine.acknowledge_readback(oid,OPERATOR,code=code)
    engine.approve(oid,OPERATOR,'CONFIRM '+oid+' '+code)
    engine.execute(oid,principal=OPERATOR)
    cid=engine.begin_correction(case,'P3',OPERATOR)['correction_id']
    code2=challenge_code(engine.issue_correction_readback(cid,OPERATOR)['text'])
    engine.acknowledge_correction_readback(cid,OPERATOR,code=code2)
    result=engine.confirm_correction(cid,OPERATOR,'CONFIRM '+cid+' '+code2)
    assert result['new_asset']=='P3'
    assert engine.get_op(oid)['state']=='COMPENSATED'
    assert engine.verify_audit()['valid']


def test_gemini_non_reservation_recommendation_blocks_model_proposal(env):
    case=incident()
    output=reasoning.analyze(case,use_ai=False)
    # Simulate a validated record from a model; this test does not contact Gemini.
    with open_db(env['db'],True) as db:
        db.execute("UPDATE reasoning_snapshot SET mode='GEMINI_TEXT_REASONING' WHERE id=?",(output['analysis_id'],))
    response=execute_tool('draft_reservation',{'incident_id':case,'part_id':'BR-6205','qty':1,'analysis_id':output['analysis_id']},OPERATOR)
    assert 'error' in response
    assert not engine.get_incident(case)['operations']


def test_model_reservation_recommendation_proposes_only(env):
    case=incident()
    output=reasoning.analyze(case,use_ai=False)
    with open_db(env['db'],True) as db:
        db.execute("UPDATE reasoning_snapshot SET mode='GEMINI_TEXT_REASONING', recommendation='PREPARE_RESERVATION' WHERE id=?",(output['analysis_id'],))
    result=execute_tool('draft_reservation',{'incident_id':case,'part_id':'BR-6205','qty':1,'analysis_id':output['analysis_id']},OPERATOR)
    assert result['state']=='PROPOSED'
    assert engine.get_incident(case)['operations'][0]['state']=='PROPOSED'
    assert env['client'].get('/state').json()['reservations']==[]


def test_human_reservation_can_override_inspection_with_reason(env):
    case=incident()
    analysis=reasoning.analyze(case,use_ai=False)
    with pytest.raises(DomainError):engine.propose(case,'RESERVE','BR-6205',analysis_id=analysis['analysis_id'],principal=OPERATOR)
    oid=engine.propose(case,'RESERVE','BR-6205',analysis_id=analysis['analysis_id'],principal=OPERATOR,override_reason='Human technician inspected bearing onsite and requested parts')
    assert engine.get_op(oid)['state']=='PROPOSED'
    audit_events=[x['kind'] for x in engine.audit_export()['audit']]
    assert 'HUMAN_RECOMMENDATION_OVERRIDE' in audit_events


def test_new_tool_allowlist_excludes_readback_and_commit(env):
    assert ALLOWED_TOOLS==frozenset({'resolve_asset','open_incident','investigate_incident','draft_reservation','correct_incident'})
    for name in ('get_readback','approve','execute','compensate','confirm_correction'):
        assert execute_tool(name,{},OPERATOR)['error']=='Tool not allowlisted'


def test_host_and_ws_origin_guard(env):
    with TestClient(app) as c:
        assert c.get('/api/health',headers={'Host':'attacker.example'}).status_code==400
        c.post('/api/login',json={'username':'operator','pin':'246810'})
        with c.websocket_connect('/ws/live',headers={'Origin':'https://evil.example'}) as ws:
            assert 'Cross-origin' in ws.receive_json()['message']


def test_direct_endpoint_cannot_approve_without_readback_nonce(env):
    with TestClient(app) as c:
        c.post('/api/login',json={'username':'operator','pin':'246810'})
        case=c.post('/api/incidents',json={'asset_id':'P2','symptoms':'Pump two trips'}).json()['incident_id']
        oid=c.post(f'/api/incidents/{case}/proposals',json={'kind':'RESERVE','part_id':'BR-6205','qty':1}).json()['operation_id']
        display=c.post(f'/api/operations/{oid}/readback').json()['text']
        real=challenge_code(display)
        assert c.post(f'/api/operations/{oid}/readback-ack',json={'interrupted':False,'code':'BADBAD00'}).status_code==422
        assert c.post(f'/api/operations/{oid}/approve',json={'confirmation':'CONFIRM '+oid+' '+real}).status_code==409
        assert c.post(f'/api/operations/{oid}/readback-ack',json={'interrupted':False,'code':real}).status_code==200
        assert c.post(f'/api/operations/{oid}/approve',json={'confirmation':'CONFIRM '+oid+' '+real}).status_code==200
