"""Final release behavior: optional paid reasoning only on explicit POST."""
from fastapi.testclient import TestClient
from server.app import app
from server import engine, reasoning
from server.common import open_db
import pytest

def test_get_reasoning_can_never_invoke_paid_model(env,monkeypatch):
    case=engine.new_incident('P2','Vibration and repeated trip')
    monkeypatch.setenv('GEMINI_API_KEY','fake-key')
    with TestClient(app) as c:
        c.post('/api/login',json={'username':'operator','pin':'246810'})
        result=c.get('/api/incidents/'+case+'/reasoning?gemini=true')
        assert result.status_code==200
        assert result.json()['mode']=='OFFLINE_RULE_PREVIEW'

def test_explicit_post_can_request_free_offline_reasoning(env):
    case=engine.new_incident('P3','Warm motor and vibration')
    with TestClient(app) as c:
        c.post('/api/login',json={'username':'operator','pin':'246810'})
        result=c.post('/api/incidents/'+case+'/reasoning',json={'gemini':False})
        assert result.status_code==200
        assert result.json()['mode']=='OFFLINE_RULE_PREVIEW'

def test_unauthenticated_explicit_reasoning_is_denied(env):
    with TestClient(app) as c:
        assert c.post('/api/incidents/INC-FAKE/reasoning',json={'gemini':True}).status_code==401

def test_measured_token_metrics_only_real_samples(env):
    result=engine.metrics()
    assert result['gemini_input_tokens_measured']==0
    assert result['gemini_output_tokens_measured']==0
    assert result['cost_per_incident_usd'] is None
    engine.record_metric('gemini_input_tokens',146,{'measured':True,'source':'test-fixture'})
    engine.record_metric('gemini_output_tokens',57,{'measured':True,'source':'test-fixture'})
    result=engine.metrics()
    assert result['gemini_input_tokens_measured']==146
    assert result['gemini_output_tokens_measured']==57
    assert result['cost_per_incident_usd'] is None
