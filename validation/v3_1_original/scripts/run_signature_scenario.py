"""Real localhost HTTP signature scenario against BOTH running services.
Does not reset unrelated data. All assets and inventory are fictional.
"""
import json
import os
import sys
from pathlib import Path
import httpx
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[1]/'.env')
except ImportError:pass

import re
def challenge_code(text):
    m=re.search(r'Verification code:\s*([A-F0-9]{8})',text)
    if not m: raise AssertionError('Server read-back code missing')
    return m.group(1)

BASE='http://127.0.0.1:8000'

def req(c,path,payload=None):
    r=c.post(path,json=payload) if payload is not None else c.get(path)
    if not r.is_success:raise RuntimeError(f'{path}: HTTP {r.status_code} — {r.text[:300]}')
    return r.json()

def approve(c,oid):
    read=req(c,f'/api/operations/{oid}/readback',{})
    assert 'Tank' in read['text']
    code=challenge_code(read['text'])
    req(c,f'/api/operations/{oid}/readback-ack',{'interrupted':False,'code':code})
    req(c,f'/api/operations/{oid}/approve',{'confirmation':'CONFIRM '+oid+' '+code})

def corrected(c,i,asset):
    pending=req(c,f'/api/incidents/{i}/correct',{'asset_id':asset,'reason':'Operator verified physical equipment label'})
    cid=pending['correction_id']
    assert pending['verification_hold']
    read=req(c,f'/api/corrections/{cid}/readback',{})
    assert asset=='P3' and 'Tank B feed' in read['text']
    code=challenge_code(read['text'])
    req(c,f'/api/corrections/{cid}/readback-ack',{'interrupted':False,'code':code})
    applied=req(c,f'/api/corrections/{cid}/confirm',{'confirmation':'CONFIRM '+cid+' '+code})
    return applied

def main():
    with httpx.Client(base_url=BASE,timeout=10.0) as c:
        status=req(c,'/api/health')
        if not status['inventory_online']:raise RuntimeError('Start TWO services first using scripts\\start_windows.bat')
        login=req(c,'/api/login',{'username':'operator','pin':os.getenv('DEMO_OPERATOR_PIN','246810')})
        assert login['role']=='operator'
        i=req(c,'/api/incidents',{'asset_id':'P2','symptoms':'Pump 2 baar-baar trip ho raha hai; vibration high'})['incident_id']
        print('1. Created',i,'· P2 · v1')
        info=req(c,f'/api/incidents/{i}/reasoning?gemini=false')
        print('2. Evidence:',info['mode'],info['recommended_step'],info['citations'][:3])
        old=req(c,f'/api/incidents/{i}/proposals',{'kind':'RESERVE','part_id':'BR-6205','qty':1})['operation_id']
        approve(c,old)
        result=req(c,f'/api/operations/{old}/execute',{'fault':'drop'})
        assert result['state']=='UNCONFIRMED',result
        print('3. Simulated lost response:',result['state'], '· key preserved')
        tentative=req(c,f'/api/incidents/{i}/correct',{'asset_id':'P3','reason':'Operator clarified Pump 3'})
        cid=tentative['correction_id']
        current=req(c,f'/api/incidents/{i}')
        assert current['incident']['asset_id']=='P2'
        assert current['incident']['version']==1
        print('4. Tentative correction:',cid,'· hold=TRUE · still P2 v1')
        read=req(c,f'/api/corrections/{cid}/readback',{})
        assert 'Tank B feed' in read['text']
        code=challenge_code(read['text'])
        req(c,f'/api/corrections/{cid}/readback-ack',{'interrupted':False,'code':code})
        applied=req(c,f'/api/corrections/{cid}/confirm',{'confirmation':'CONFIRM '+cid+' '+code})
        assert applied['new_asset']=='P3' and applied['new_version']==2
        print('5. Authenticated correction:',applied['new_asset'],'v2')
        reconciled=req(c,f'/api/operations/{old}/reconcile',{})
        assert reconciled['state']=='COMPENSATED',reconciled
        print('6. Unknown old reservation reconciled →',reconciled['state'],'(verified release)')
        new=req(c,f'/api/incidents/{i}/proposals',{'kind':'RESERVE','part_id':'BR-6307','qty':1})['operation_id']
        approve(c,new)
        outcome=req(c,f'/api/operations/{new}/execute',{'fault':'none'})
        assert outcome['state']=='COMMITTED',outcome
        print('7. New BR-6307 reservation →',outcome['state'])
        inc=req(c,f'/api/incidents/{i}')
        assert {x['state'] for x in inc['operations']}=={'COMPENSATED','COMMITTED'}
        audit=req(c,'/api/audit')['verification'];assert audit['valid']
        print('8. Audit chain PASS:',audit['checked'],'events')
        print(json.dumps({'incident':i,'original_operation':old,'replacement_operation':new,
                          'final_asset':'P3','states':{x['id']:x['state'] for x in inc['operations']},
                          'verified_audit':audit['valid'],'simulated':True},indent=2))
    return 0
if __name__=='__main__':
    try:sys.exit(main())
    except Exception as exc:print('FAILED:',str(exc));sys.exit(1)
