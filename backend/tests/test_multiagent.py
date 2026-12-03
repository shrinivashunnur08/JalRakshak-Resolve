from conftest import incident,auth
from app.multiagent import normalize_result, SPECIALIST_TASKS


def test_normalize_discards_invented_citations():
    data=normalize_result('Evidence',{
       'findings':['Potential bearing issue (not confirmed)'],
       'source_ids':['SIM-KB-001','FAKE-999','SIM-KB-001'],
       'missing_evidence':['Actual instrument reading'],
       'uncertainty':'Measured evidence not available'},
       {'SIM-KB-001'})
    assert data['source_ids']==['SIM-KB-001']
    assert data['read_only'] and data['action_authority'] is False


def test_reject_non_json_payload():
    try:
        normalize_result('Diagnosis',['not object'],{'SIM-KB-001'})
    except ValueError:
        return
    assert False,'Expected invalid specialist response to be rejected'


def test_four_actual_specialist_responsibilities():
    assert set(SPECIALIST_TASKS)=={'Diagnosis','Evidence','Planning','Recovery'}


def test_consent_protection_without_live_credentials(client):
    inc,_=incident(client)
    h=auth(client,'operator')
    result=client.post('/api/incidents/'+inc+'/gemini-specialists',headers=h,json={'consent_to_send':False})
    assert result.status_code==422


def test_live_model_not_silently_faked(client,monkeypatch):
    inc,_=incident(client)
    h=auth(client,'operator')
    monkeypatch.setenv('JR_GEMINI_PROVIDER','developer')
    monkeypatch.delenv('GEMINI_API_KEY',raising=False)
    monkeypatch.delenv('GOOGLE_API_KEY',raising=False)
    result=client.post('/api/incidents/'+inc+'/gemini-specialists',headers=h,json={'consent_to_send':True})
    assert result.status_code==503
