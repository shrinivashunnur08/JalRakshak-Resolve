from conftest import auth
from app.intake import interpret
from app.db import connection


def test_english_identification_readback_required(client):
    result=interpret('Pump 2 vibration high')
    assert result['candidate_asset_id']=='P-02'
    assert result['candidate_details']['site']=='North Works'
    assert result['requires_readback'] and not result['can_commit_operation']


def test_hinglish_correction_keeps_both_mentions(client):
    result=interpret('Pump 2 nahi Pump 3 hai, vibration high')
    assert result['correction_indicated'] is True
    assert result['asset_mentions']==['P-02','P-03']
    assert result['candidate_asset_id'] is None


def test_hindi_number_and_marathi_correction(client):
    result=interpret('पंप तीन नाही पंप चार')
    assert result['correction_indicated'] is True
    assert result['asset_mentions']==['P-03','P-04']


def test_unknown_asset_not_accepted(client):
    result=interpret('Pump 9 failed')
    assert result['unknown_assets']==['P-09']
    assert result['candidate_asset_id'] is None


def test_api_requires_authentication_and_csrf(client):
    response=client.post('/api/intake/interpret',json={'text':'Pump 2'})
    assert response.status_code==401
    auth(client,'operator')
    response=client.post('/api/intake/interpret',json={'text':'Pump 2'})
    assert response.status_code==403


def test_api_read_only_with_authenticated_technician(client):
    headers=auth(client,'technician')
    before={}
    with connection() as db:
        for table in ['incidents','operations','reservations','approvals']:
            before[table]=db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0]
    response=client.post('/api/intake/interpret',headers=headers,json={'text':'Pump 2 nahi Pump 3 hai'})
    assert response.status_code==200
    assert response.json()['correction_indicated'] is True
    with connection() as db:
        for table,n in before.items():
            assert db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0]==n

