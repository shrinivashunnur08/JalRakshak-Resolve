from conftest import issue_op,ack_op,approve_op,issue_corr,ack_corr,confirm_corr,challenge_code
import concurrent.futures
import threading
import time
import pytest
from server import engine, external
from conftest import OPERATOR, SUPERVISOR, confirm_correction
from server.common import open_db, DomainError, digest

def open_p2():return engine.new_incident('P2','Pump 2 trip ho raha hai, vibration high hai')

def test_normal_approved_inventory_commit_and_audit(env,prepare):
    i=open_p2();op=prepare(i)
    assert engine.execute(op,principal=OPERATOR)['state']=='COMMITTED'
    state=env['client'].get('/state').json()
    assert len(state['reservations'])==1
    assert state['reservations'][0]['state']=='ACTIVE'
    assert engine.verify_audit()['valid']


def test_correction_cascade_verified_release_fresh_approval(env,prepare):
    i=open_p2();old=prepare(i);engine.execute(old,principal=OPERATOR)
    result=confirm_correction(i,'P3')
    assert result['new_version']==2
    assert engine.get_op(old)['state']=='COMPENSATED'
    with pytest.raises(DomainError):engine.propose(i,'RESERVE','BR-6205',1)
    new=engine.propose(i,'RESERVE','BR-6307',1)
    assert engine.get_op(new)['state']=='PROPOSED'
    assert engine.get_op(new)['op_key']!=engine.get_op(old)['op_key']
    issue_op(new);ack_op(new);approve_op(new,OPERATOR,'CONFIRM '+new)
    assert engine.execute(new,principal=OPERATOR)['state']=='COMMITTED'
    reservations=env['client'].get('/state').json()['reservations']
    assert {r['state'] for r in reservations}=={'RELEASED','ACTIVE'}


def test_approval_is_not_reusable_across_correction(env,prepare):
    i=open_p2();op=prepare(i)
    confirm_correction(i,'P3')
    assert engine.get_op(op)['state']=='CANCELLED'
    with pytest.raises(DomainError):engine.execute(op,principal=OPERATOR)


def test_unconfirmed_response_drop_then_reconcile(env,prepare):
    i=open_p2();op=prepare(i)
    assert engine.execute(op,'drop',principal=OPERATOR)['state']=='UNCONFIRMED'
    assert engine.reconcile(op)['state']=='COMMITTED'
    assert len(env['client'].get('/state').json()['reservations'])==1


def test_stale_unknown_then_late_success_compensates(env,prepare):
    i=open_p2();op=prepare(i)
    assert engine.execute(op,'drop',principal=OPERATOR)['state']=='UNCONFIRMED'
    correction=confirm_correction(i,'P3')
    assert op in correction['needs_reconciliation']
    assert engine.get_op(op)['state']=='UNCONFIRMED'
    assert engine.reconcile(op)['state']=='COMPENSATED'
    assert env['client'].get('/state').json()['reservations'][0]['state']=='RELEASED'


def test_unknown_blocks_another_part_commit(env,prepare):
    i=open_p2();op=prepare(i);engine.execute(op,'drop',principal=OPERATOR);confirm_correction(i,'P3')
    second=engine.propose(i,'RESERVE','BR-6307',1)
    issue_op(second);ack_op(second);approve_op(second,OPERATOR,'CONFIRM '+second)
    with pytest.raises(DomainError):engine.execute(second,principal=OPERATOR)
    engine.reconcile(op)
    assert engine.execute(second,principal=OPERATOR)['state']=='COMMITTED'


def test_time_based_dedupe_is_not_primary_key(env,prepare):
    i=open_p2();op=prepare(i)
    key=engine.get_op(op)['op_key']
    engine.execute(op,principal=OPERATOR)
    assert engine.execute(op,principal=OPERATOR)['idempotent_replay']
    assert engine.get_op(op)['op_key']==key
    assert len(env['client'].get('/state').json()['reservations'])==1


def test_payload_conflict_same_key_is_rejected_atomically(env):
    c=env['client'];key=digest('one-key')
    base={'key':key,'incident_id':'INC-X','part_id':'BR-6205','qty':1,'payload_hash':'aaa'}
    a=c.post('/reserve',json=base)
    assert a.status_code==200
    b=c.post('/reserve',json={**base,'qty':2,'payload_hash':'bbb'})
    assert b.status_code==409
    assert len(c.get('/state').json()['reservations'])==1


def test_insufficient_stock_rejected(env,prepare):
    from server.common import open_db
    with open_db(env['external_db'],True) as db:db.execute("UPDATE stock SET on_hand=0 WHERE part_id='BR-6205'")
    i=open_p2();op=prepare(i)
    assert engine.execute(op,principal=OPERATOR)['state']=='REJECTED'
    assert not env['client'].get('/state').json()['reservations']


def test_last_unit_concurrent_across_two_incidents(env,prepare):
    with open_db(env['external_db'],True) as db:db.execute("UPDATE stock SET on_hand=1 WHERE part_id='BR-6205'")
    i=open_p2();j=open_p2();o1=prepare(i);o2=prepare(j)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(engine.execute,o1,principal=OPERATOR),pool.submit(engine.execute,o2,principal=OPERATOR)]
        results=[f.result() for f in futures]
    assert sorted(r['state'] for r in results)==['COMMITTED','REJECTED']
    assert len([r for r in env['client'].get('/state').json()['reservations'] if r['state']=='ACTIVE'])==1


def test_same_incident_same_part_quantity_cannot_over_reserve(env,prepare):
    i=open_p2();op=prepare(i);engine.execute(op,principal=OPERATOR)
    with pytest.raises(DomainError):engine.propose(i,'RESERVE','BR-6205',2)
    r=engine.amend_reservation(op,2,OPERATOR)
    assert r['state']=='AWAITING_NEW_APPROVAL'
    next_op=r['operation_id']
    assert engine.get_op(next_op)['epoch']==1
    assert engine.get_op(op)['state']=='COMPENSATED'


def test_correction_back_to_original_starts_new_epoch(env,prepare):
    i=open_p2();op=prepare(i);engine.execute(op,principal=OPERATOR)
    confirm_correction(i,'P3');confirm_correction(i,'P2')
    new=engine.propose(i,'RESERVE','BR-6205',1)
    assert engine.get_op(new)['epoch']==1
    assert engine.get_op(new)['op_key']!=engine.get_op(op)['op_key']


def test_interrupt_during_readback_clears_ack(env):
    i=open_p2();op=engine.propose(i,'RESERVE','BR-6205')
    issue_op(op);ack_op(op,interrupted=True)
    with pytest.raises(DomainError):approve_op(op,OPERATOR,'CONFIRM '+op)
    issue_op(op);ack_op(op)
    assert approve_op(op,OPERATOR,'CONFIRM '+op)


def test_tier3_approval_supervisor_only(env):
    i=open_p2();op=engine.propose(i,'WORKORDER',description='Inspection only')
    issue_op(op);ack_op(op)
    with pytest.raises(DomainError):approve_op(op,OPERATOR,'CONFIRM '+op)
    approve_op(op,SUPERVISOR,'CONFIRM '+op)
    assert engine.execute(op,principal=SUPERVISOR)['state']=='COMMITTED'
    assert env['client'].get('/state').json()['workorders'][0]['state']=='DRAFT'


def test_held_parent_with_irreversible_child(env,prepare):
    i=open_p2()
    reserve=prepare(i);engine.execute(reserve,principal=OPERATOR)
    wo=prepare(i,kind='WORKORDER',part='BR-6205',depends_on=reserve,role='supervisor');engine.execute(wo,principal=SUPERVISOR)
    note=prepare(i,kind='NOTIFY',part='BR-6205',depends_on=wo,role='supervisor');engine.execute(note,principal=SUPERVISOR)
    confirm_correction(i,'P3')
    assert engine.get_op(wo)['state']=='INVALIDATED_HELD'
    assert engine.get_op(reserve)['state']=='INVALIDATED_HELD'
    assert engine.get_op(note)['state']=='INVALIDATED_HELD'
    assert env['client'].get('/state').json()['reservations'][0]['state']=='ACTIVE'


def test_shared_tank_not_double_counted(env):
    p=engine.impact_plan('P2')
    ta=next(t for t in p['tanks'] if t['tank_id']=='TA')
    assert ta['total_demand_klh']==18
    assert ta['net_drawdown_klh']==6
    assert ta['shared_buffer_hours']==5.83
    assert ta['households_at_risk']==400
    tb=next(t for t in p['tanks'] if t['tank_id']=='TB')
    assert tb['households_at_risk']==0


def test_audit_chain_detects_tampering(env,prepare):
    i=open_p2();op=prepare(i);engine.execute(op,principal=OPERATOR)
    assert engine.verify_audit()['valid']
    with open_db(env['db'],True) as db:
        db.execute("UPDATE audit SET payload='{}' WHERE seq=(SELECT MIN(seq) FROM audit)")
    assert engine.verify_audit()['valid'] is False


def test_entity_resolution_spoken_vernacular(env):
    for s,id_ in [('Pump 2 trip ho raha hai','P2'),('pump do vibration','P2'),('पंप तीन हिल रहा है','P3'),('motor 1 trip','P1')]:
        assert engine.resolve_asset(s)['asset']['id']==id_
    assert not engine.resolve_asset('pump 2 aur pump 3')['matched']


def test_correction_during_compensation_does_not_cancel_original_release(env,prepare,monkeypatch):
    i=open_p2();op=prepare(i);engine.execute(op,principal=OPERATOR)
    original=engine.external_post;go=threading.Event();release=threading.Event()
    def delayed(path,data,timeout=3):
        if path=='/release':go.set();release.wait(5)
        return original(path,data,timeout)
    monkeypatch.setattr(engine,'external_post',delayed)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        f=pool.submit(engine.compensate,op,OPERATOR)
        assert go.wait(3)
        confirm_correction(i,'P3')
        confirm_correction(i,'P2')
        assert engine.get_op(op)['state']=='COMPENSATING'
        with pytest.raises(DomainError):engine.propose(i,'RESERVE','BR-6205',1)
        release.set();assert f.result()['state']=='COMPENSATED'
    assert engine.propose(i,'RESERVE','BR-6205',1)


def test_unconfirmed_late_response_not_cancelled_silently(env,prepare):
    i=open_p2();op=prepare(i);engine.execute(op,'drop',principal=OPERATOR)
    confirm_correction(i,'P3')
    assert engine.get_op(op)['state']=='UNCONFIRMED'
    assert engine.reconcile(op)['state']=='COMPENSATED'
    assert engine.verify_audit()['valid']


def test_supervisor_must_provide_real_resolution_rationale_for_held_parent(env,prepare):
    i=open_p2();reserve=prepare(i);engine.execute(reserve,principal=OPERATOR)
    wo=prepare(i,kind='WORKORDER',part='BR-6205',depends_on=reserve,role='supervisor');engine.execute(wo,principal=SUPERVISOR)
    notify=prepare(i,kind='NOTIFY',part='BR-6205',depends_on=wo,role='supervisor');engine.execute(notify,principal=SUPERVISOR)
    confirm_correction(i,'P3')
    assert engine.get_op(reserve)['state']=='INVALIDATED_HELD'
    with pytest.raises(DomainError):engine.resolve_held(reserve,'release_parent',OPERATOR,'I confirmed the downstream notification was addressed')
    with pytest.raises(DomainError):engine.resolve_held(reserve,'revalidate',SUPERVISOR,'I confirmed the downstream notification was addressed')
    r=engine.resolve_held(reserve,'release_parent',SUPERVISOR,'I confirmed downstream dispatch was recalled and the storekeeper approved return of the part')
    assert r['state']=='COMPENSATED'
    assert engine.get_op(notify)['state']=='INVALIDATED_HELD'
