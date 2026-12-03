import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.auth import make_user

PASSWORD='JrTestPassword-2026!'

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv('JR_DATABASE_PATH',str(tmp_path/'isolated-test.db'))
    monkeypatch.delenv('GEMINI_API_KEY',raising=False)
    monkeypatch.delenv('GOOGLE_API_KEY',raising=False)
    with TestClient(app) as c:
        for role in ('admin','supervisor','operator','technician'):
            make_user(role+'01',PASSWORD,role)
        yield c

def auth(client,role='operator'):
    resp=client.post('/api/login',json={'username':role+'01','password':PASSWORD})
    assert resp.status_code==200,resp.text
    return {'X-CSRF-Token':resp.json()['csrf_token']}

def incident(client,role='operator',asset_id='P-02'):
    headers=auth(client,role)
    r=client.post('/api/incidents',headers=headers,json={'asset_id':asset_id,'description':'Pump trips and vibration is unusually high at site'})
    assert r.status_code==201,r.text
    return r.json()['id'],headers
