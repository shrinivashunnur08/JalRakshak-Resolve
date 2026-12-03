"""Real network timing race: a slow remote reservation and a confirmed asset correction.
Both local HTTP servers must already be running. No real infrastructure is touched.
"""
import os,sys,time,concurrent.futures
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

def call(c,path,body):
 r=c.post(path,json=body)
 r.raise_for_status();return r.json()

def main():
 with httpx.Client(base_url=BASE,timeout=12) as c:
  call(c,'/api/login',{'username':'operator','pin':os.getenv('DEMO_OPERATOR_PIN','246810')})
  i=call(c,'/api/incidents',{'asset_id':'P2','symptoms':'Slow Pump 2 fault; correction during remote write'})['incident_id']
  op=call(c,f'/api/incidents/{i}/proposals',{'kind':'RESERVE','part_id':'BR-6205','qty':1})['operation_id']
  code=challenge_code(call(c,f'/api/operations/{op}/readback',{})['text'])
  call(c,f'/api/operations/{op}/readback-ack',{'interrupted':False,'code':code})
  call(c,f'/api/operations/{op}/approve',{'confirmation':'CONFIRM '+op+' '+code})
  with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
   future=pool.submit(call,c,f'/api/operations/{op}/execute',{'fault':'slow'})
   time.sleep(.2)
   pending=call(c,f'/api/incidents/{i}/correct',{'asset_id':'P3','reason':'Physical label confirmed during slow request'})
   cid=pending['correction_id'];print('Correction proposed while request in flight:',cid)
   code=challenge_code(call(c,f'/api/corrections/{cid}/readback',{})['text'])
   call(c,f'/api/corrections/{cid}/readback-ack',{'interrupted':False,'code':code})
   result=call(c,f'/api/corrections/{cid}/confirm',{'confirmation':'CONFIRM '+cid+' '+code})
   print('Corrected to',result['new_asset'],'v',result['new_version'])
   first=future.result()
   print('Timed-out request:',first['state'])
   assert first['state']=='UNCONFIRMED'
  time.sleep(2.5)
  for attempt in range(7):
   outcome=call(c,f'/api/operations/{op}/reconcile',{})
   print('Reconcile',attempt+1,outcome['state'])
   if outcome['state']=='COMPENSATED':break
   time.sleep(.6)
  else:raise AssertionError('Expected COMPENSATED after late remote success')
  assert c.get('/api/audit').json()['verification']['valid']
  print('PASS: late external success compensated, old part released, audit valid, no extra commitment')
 return 0
if __name__=='__main__':
 try:sys.exit(main())
 except Exception as exc:print('FAILED:',str(exc)[:500]);sys.exit(1)
