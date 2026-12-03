from conftest import auth,incident
from app.agents import evaluate_text

def test_evidence_and_specialists(client):
    inc,_=incident(client)
    auth(client)
    r=client.get(f'/api/incidents/{inc}/evidence')
    assert r.status_code==200 and len(r.json()['evidence'])>=1
    r=client.get(f'/api/incidents/{inc}/agent-review')
    assert r.status_code==200 and r.json()['model_agents_running'] is False
    assert len(r.json()['specialists'])==5
    assert r.json()['action_authority'] is False

def test_text_correction_readback_rule():
    assert evaluate_text('Pump 2 trip ho raha hai')['asset_mentions_unverified']==['P-02']
    both=evaluate_text('Pump 2 no, Pump 3 is correct')
    assert both['requires_readback'] is True

def test_gemini_requires_consent(client):
    inc,_=incident(client);h=auth(client)
    r=client.post(f'/api/incidents/{inc}/gemini-critique',headers=h,json={'consent_to_send':False})
    assert r.status_code==422

def test_sensor_descriptive_not_predictive(client):
    h=auth(client)
    for i in range(9):
        r=client.post('/api/sensors/readings',headers=h,json={'asset_id':'P-02','measured_at':f'2026-11-01T12:{i:02d}:00Z','vibration_mm_s':2.2+i*.05,'temperature_c':35,'source':'MANUAL_DEMO_ENTRY'})
        assert r.status_code==201
    result=client.get('/api/sensors/P-02/insights').json()
    assert result['sample_count']==9
    assert result['mode']=='DESCRIPTIVE_ONLY'
    assert result['predictive_model_validated'] is False

def test_audit_role_restricted(client):
    auth(client)
    assert client.get('/api/audit').status_code==403
    auth(client,'supervisor')
    assert client.get('/api/audit').status_code==200

def test_untrusted_user_cannot_upload_manual(client):
    h=auth(client,'operator')
    r=client.post('/api/knowledge/upload',headers=h,files={'document':('test.pdf',b'%PDF-1.4 fake','application/pdf')},data={'model':'AQUA-200'})
    assert r.status_code==403
