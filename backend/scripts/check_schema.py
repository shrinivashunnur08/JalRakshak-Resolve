"""Read-only structural verification after additive database initialization."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.db import connection,init_db
REQUIRED={
 'assets':{'id','site','tank','model','bearing'},
 'incidents':{'id','asset_id','description','status','version','created_by'},
 'users':{'id','username','role','password_hash','active','created_at'},
 'sessions':{'token_hash','csrf_token','expires_at','user_id'},
 'audit_events':{'id','actor_id','action','detail'},
 'proposals':{'id','base_version','asset_id','part_no','state'},
 'approvals':{'id','payload_hash','base_version'},
 'reservations':{'id','part_no','state','approval_id'},
 'operations':{'id','idem_key','outcome'},
 'work_orders':{'id','status','completion_note'},
 'sensor_readings':{'id','asset_id','vibration_mm_s'},
 'knowledge':{'id','title','provenance'},
 'preventive_plans':{'id','asset_id','cadence_days','next_due','checklist'},
 'preventive_visits':{'id','plan_id','asset_id','due_date','status','submitted_by','verified_by'},
}
def main():
 init_db();errors=0
 with connection() as db:
  for table,required in REQUIRED.items():
   actual={r['name'] for r in db.execute(f'PRAGMA table_info("{table}")')}
   missing=required-actual
   if missing:errors+=1;print('FAIL',table,'missing',sorted(missing))
   else:print('PASS',table)
   
  print('INTEGRITY:',db.execute('PRAGMA quick_check').fetchone()[0])
 print('SCHEMA CHECK', 'FAILED' if errors else 'PASSED')
 return int(bool(errors))
if __name__=='__main__':raise SystemExit(main())
