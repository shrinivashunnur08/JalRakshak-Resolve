"""Reproducible local tests. No fabricated accuracy numbers.
Usage from project root: python scripts/run_fault_suite.py
"""
import subprocess,sys,datetime,json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
log=root/'data'/'last_fault_report.txt'
cmd=[sys.executable,'-m','pytest','tests','-q','-rA']
p=subprocess.run(cmd,cwd=root,capture_output=True,text=True)
text=(p.stdout or '')+'\n'+(p.stderr or '')
log.write_text(text,encoding='utf-8')
result={'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'command':' '.join(cmd),
 'exit_code':p.returncode,'synthetic_suite':True,'implementation_verified':p.returncode==0,
 'scope':'Local SQLite, ASGI TestClient mock HTTP, reference-model sequences; no live Gemini voice or production-scale test',
 'test_output':str(log.relative_to(root))}
m=re.search(r'(\d+) passed',text);result['tests_passed']=int(m.group(1)) if m else None
m=re.search(r'(\d+) failed',text);result['tests_failed']=int(m.group(1)) if m else 0 if p.returncode==0 else None
(root/'data'/'last_fault_report.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(text);print('\nSummary saved to data/last_fault_report.json')
sys.exit(p.returncode)
