import pytest
import httpx
from fastapi.testclient import TestClient
from server import seed, engine, external
from server.auth import Principal
from server.internal_auth import service_token
OPERATOR = Principal("operator","operator","test-session")
SUPERVISOR = Principal("supervisor","supervisor","test-session")

def confirm_correction(incident_id,asset,principal=OPERATOR):
    c=engine.begin_correction(incident_id,asset,principal)
    cid=c["correction_id"]
    issue_corr(cid,principal)
    ack_corr(cid,principal)
    return confirm_corr(cid,principal,"CONFIRM "+cid)

@pytest.fixture
def env(tmp_path,monkeypatch):
    app_db=tmp_path/'app.sqlite3';ext_db=tmp_path/'inventory.sqlite3'
    monkeypatch.setattr(seed,'APPDB',app_db)
    monkeypatch.setattr(seed,'EXTDB',ext_db)
    monkeypatch.setattr(engine,'APPDB',app_db)
    from server import reasoning
    monkeypatch.setattr(reasoning,'APPDB',app_db)
    monkeypatch.setattr(external,'EXTDB',ext_db)
    seed.init_app_db()
    seed.init_inventory_db()
    external.ensure_request_table()
    client=TestClient(external.app,headers={"X-JR-Internal-Key":service_token()})
    def post(path,body,timeout=3):
        r=client.post(path,json=body);r.raise_for_status();return r.json()
    def get(path,timeout=3):
        r=client.get(path);r.raise_for_status();return r.json()
    monkeypatch.setattr(engine,'external_post',post)
    monkeypatch.setattr(engine,'external_get',get)
    yield {'client':client,'db':app_db,'external_db':ext_db}
    client.close()

def approved(i,part='BR-6205',kind='RESERVE',depends_on=None,role='operator'):
    op=engine.propose(i,kind,part,1,depends_on=depends_on)
    principal=SUPERVISOR if role=='supervisor' else OPERATOR
    issue_op(op,principal)
    ack_op(op,principal)
    approve_op(op,principal,'CONFIRM '+op)
    return op

@pytest.fixture
def prepare():return approved

# Test adapters still call REAL v3 engine functions; challenge codes are never guessed.
import re
_CHALLENGES={}
def challenge_code(text):
    match=re.search(r'Verification code:\s*([A-F0-9]{8})',str(text))
    assert match, 'Expected a server-issued one-time read-back challenge'
    return match.group(1)

def issue_op(opid,principal=OPERATOR):
    text=engine.issue_readback(opid,principal)
    _CHALLENGES[('operation',opid)]=challenge_code(text)
    return text

def ack_op(opid,principal=OPERATOR,interrupted=False):
    return engine.acknowledge_readback(opid,principal,interrupted=interrupted,code=_CHALLENGES.get(('operation',opid),''))

def approve_op(opid,principal,confirmation=''):
    if confirmation.strip().upper()=='CONFIRM '+opid.upper():
        confirmation+=' '+_CHALLENGES.get(('operation',opid),'')
    return engine.approve(opid,principal,confirmation)

def issue_corr(cid,principal=OPERATOR):
    response=engine.issue_correction_readback(cid,principal)
    _CHALLENGES[('correction',cid)]=challenge_code(response['text'])
    return response

def ack_corr(cid,principal=OPERATOR,interrupted=False):
    return engine.acknowledge_correction_readback(cid,principal,interrupted=interrupted,code=_CHALLENGES.get(('correction',cid),''))

def confirm_corr(cid,principal,confirmation):
    if confirmation.strip().upper()=='CONFIRM '+cid.upper():
        confirmation+=' '+_CHALLENGES.get(('correction',cid),'')
    return engine.confirm_correction(cid,principal,confirmation)
