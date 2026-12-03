from conftest import PASSWORD,auth,incident
from app.db import connection

def test_valid_login_and_session(client):
    auth(client,'supervisor')
    data=client.get('/api/session').json()
    assert data['authenticated'] is True and data['user']['role']=='supervisor'
    assert 'proposal:approve' in data['user']['permissions']

def test_bad_password(client):
    assert client.post('/api/login',json={'username':'operator01','password':'wrong'}).status_code==401

def test_no_csrf(client):
    auth(client)
    assert client.post('/api/incidents',json={'asset_id':'P-01','description':'Pump sound suddenly abnormal'}).status_code==403

def test_untrusted_origin(client):
    assert client.post('/api/login',headers={'Origin':'https://untrusted.example'},json={'username':'operator01','password':PASSWORD}).status_code==403

def test_technician_read_only_incident(client):
    auth(client,'technician')
    assert client.get('/api/bootstrap').status_code==200
    assert client.post('/api/incidents',headers={'X-CSRF-Token':'incorrect'},json={'asset_id':'P-02','description':'Pump motor trips repeatedly'}).status_code==403

def test_technician_cannot_create_with_good_csrf(client):
    headers=auth(client,'technician')
    assert client.post('/api/incidents',headers=headers,json={'asset_id':'P-02','description':'Pump motor trips repeatedly'}).status_code==403

def test_logout_revokes(client):
    headers=auth(client)
    assert client.post('/api/logout',headers=headers).status_code==200
    assert client.get('/api/session').json()['authenticated'] is False

def test_admin_can_add_user(client):
    h=auth(client,'admin')
    r=client.post('/api/users',headers=h,json={'username':'technician02','password':'SomeLongPassword!123','role':'technician'})
    assert r.status_code==201
    assert 'technician02' in [x['username'] for x in client.get('/api/users').json()['users']]

def test_operator_cannot_manage_users(client):
    h=auth(client)
    assert client.get('/api/users').status_code==403
    assert client.post('/api/users',headers=h,json={'username':'newadmin','password':'SomeLongPassword!123','role':'admin'}).status_code==403

def test_last_admin_guard(client):
    h=auth(client,'admin')
    with connection() as db:
        ident=db.execute("SELECT id FROM users WHERE username='admin01'").fetchone()['id']
    assert client.patch('/api/users/'+ident,headers=h,json={'active':False}).status_code==400

def test_password_change_other_sessions(client):
    h=auth(client)
    r=client.post('/api/change-password',headers=h,json={'current_password':PASSWORD,'new_password':'NewSecretPassword-2026!'})
    assert r.status_code==200
    assert client.post('/api/logout',headers=h).status_code==200
    assert client.post('/api/login',json={'username':'operator01','password':PASSWORD}).status_code==401
    assert client.post('/api/login',json={'username':'operator01','password':'NewSecretPassword-2026!'}).status_code==200

def test_five_failures_lock(client):
    for i in range(5):
        assert client.post('/api/login',json={'username':'operator01','password':'invalid'}).status_code==401
    assert client.post('/api/login',json={'username':'operator01','password':PASSWORD}).status_code==429
