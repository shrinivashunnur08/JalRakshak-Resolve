"""Isolated hosted-account and cross-role regression; no cloud requests."""
import os
import sys
import tempfile
from pathlib import Path
from uuid import uuid4
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient

def main():
    with tempfile.TemporaryDirectory() as temp:
        base=Path(temp); (base/'index.html').write_text('Test static build')
        passwords={u: 'OnlyForTest-'+u+'-2026!' for u in ('demo-admin','demo-supervisor','demo-operator','demo-technician')}
        os.environ.update(JR_DATABASE_PATH=str(base/'test.db'), JR_ALLOWED_ORIGIN='https://testserver', JR_FRONTEND_DIST=temp, JR_HOSTED_AI_ENABLED='false', JR_DEMO_PASSWORD=passwords['demo-supervisor'], JR_ADMIN_PASSWORD=passwords['demo-admin'], JR_OPERATOR_PASSWORD=passwords['demo-operator'], JR_TECHNICIAN_PASSWORD=passwords['demo-technician'])
        from app.hosted import app, initialize_hosted_accounts
        from app.db import connection
        from starlette.websockets import WebSocketDisconnect
        with TestClient(app,base_url='https://testserver') as c:
            def login(name):
                c.cookies.clear()
                result=c.post('/api/login',json={'username':name,'password':passwords[name]})
                assert result.status_code==200,result.text
                assert 'Secure' in result.headers['set-cookie']
                return result.json()['user'],{'X-CSRF-Token':result.json()['csrf_token']}
            def post(path,body,h,status):
                response=c.post(path,json=body,headers=h); assert response.status_code==status,(path,response.status_code,response.text); return response.json()
            admin,h=login('demo-admin'); assert admin['role']=='admin'
            users=c.get('/api/users').json()['users']; assert len(users)==4
            operator,h=login('demo-operator'); assert operator['role']=='operator' and c.get('/api/users').status_code==403
            inc=post('/api/incidents',{'asset_id':'P-02','description':'Demonstration pump tripping and high vibration'},h,201)['id']
            route='/api/incidents/'+inc
            p=post(route+'/proposals',{'note':'Check bearing and confirm equipment identity'},h,201)
            body={'proposal_id':p['id'],'expected_version':1,'idempotency_key':str(uuid4())}
            post(route+'/approve',body,h,403)
            supervisor,h=login('demo-supervisor'); assert supervisor['role']=='supervisor'
            first=post(route+'/approve',body,h,200); assert first['outcome']=='COMMITTED'
            post(route+'/gemini-specialists',{'consent_to_send':True},h,403)
            try:
                with c.websocket_connect('/api/voice/live'): raise AssertionError('AI WebSocket not blocked')
            except WebSocketDisconnect as exc: assert exc.code==1008
            _,h=login('demo-operator'); corrected=post(route+'/correct',{'new_asset_id':'P-03','expected_version':2},h,200); assert corrected['fresh_approval_required']
            p=post(route+'/proposals',{'note':'Replacement bearing for verified Pump 3'},h,201)
            assert p['part_no']=='BR-6307'
            _,h=login('demo-supervisor'); post(route+'/approve',{'proposal_id':p['id'],'expected_version':3,'idempotency_key':str(uuid4())},h,200)
            technician=next(u for u in users if u['role']=='technician'); wo=post(route+'/work-orders',{'assigned_to':technician['id']},h,201)['id']
            _,h=login('demo-operator'); post('/api/work-orders/'+wo+'/submit',{'evidence_note':'Example inspection completed and recorded'},h,403)
            tech,h=login('demo-technician'); assert tech['role']=='technician'
            post('/api/incidents',{'asset_id':'P-02','description':'Unauthorized report attempt'},h,403)
            post('/api/work-orders/'+wo+'/submit',{'evidence_note':'Example inspection completed and recorded'},h,200)
            post('/api/work-orders/'+wo+'/verify',{},h,403)
            _,h=login('demo-supervisor'); post('/api/work-orders/'+wo+'/verify',{},h,200)
            # Confirm secret rotation and revocation in persistent database.
            _,h=login('demo-operator'); os.environ['JR_OPERATOR_PASSWORD']='Rotated-Test-Operator-2026!'; initialize_hosted_accounts(); assert not c.get('/api/session').json()['authenticated']
            passwords['demo-operator']=os.environ['JR_OPERATOR_PASSWORD']; login('demo-operator')
            os.environ.pop('JR_OPERATOR_PASSWORD'); initialize_hosted_accounts(); assert not c.get('/api/session').json()['authenticated']
            with connection() as db: assert db.execute('SELECT COUNT(*) FROM users').fetchone()[0]==4
        print('PASS: four hosted roles, permission boundaries, correction, assigned work-order completion, independent verification, AI isolation, password rotation and account disabling')
if __name__=='__main__': main()
