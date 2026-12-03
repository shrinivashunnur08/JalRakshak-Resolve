from conftest import auth,incident

def test_health(client):
    r=client.get('/api/health');assert r.status_code==200 and r.json()['status']=='ok'

def test_requires_session(client):
    assert client.get('/api/bootstrap').status_code==401
    assert client.post('/api/incidents',json={'asset_id':'P-02','description':'Enough descriptive characters'}).status_code==401

def test_seeded_assets(client):
    auth(client)
    r=client.get('/api/bootstrap');assert r.status_code==200
    assert len(r.json()['assets'])==4 and r.json()['incidents']==[] and r.json()['demo'] is True

def test_create_read_incident(client):
    ident,_=incident(client)
    r=client.get('/api/incidents/'+ident)
    assert r.status_code==200 and r.json()['incident']['asset_id']=='P-02'
    assert r.json()['incident']['version']==1
    assert len(r.json()['events'])==1

def test_unknown_asset_rejected(client):
    headers=auth(client)
    assert client.post('/api/incidents',headers=headers,json={'asset_id':'P-99','description':'Pump motor vibration strongly suspected'}).status_code==404

def test_invalid_description_rejected(client):
    headers=auth(client)
    assert client.post('/api/incidents',headers=headers,json={'asset_id':'P-02','description':'Short'}).status_code==422

def test_extra_fields_not_accepted(client):
    headers=auth(client)
    assert client.post('/api/incidents',headers=headers,json={'asset_id':'P-02','description':'Adequate incident explanation','action':'reserve'}).status_code==422
