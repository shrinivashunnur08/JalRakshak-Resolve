from conftest import issue_op,ack_op,approve_op,issue_corr,ack_corr,confirm_corr,challenge_code
"""Two-phase correction, temporary hold, delayed remote successes, recovery tiers."""
import pytest
from datetime import datetime,timedelta,timezone
from server import engine
from server.common import DomainError,open_db
from conftest import OPERATOR,SUPERVISOR,confirm_correction


def create_case():return engine.new_incident('P2','Pump 2 baar-baar trip ho raha hai; vibration high')

def begin(i,principal=OPERATOR):return engine.begin_correction(i,'P3',principal)['correction_id']

def approved(i,kind='RESERVE',depends_on=None,principal=OPERATOR):
    oid=engine.propose(i,kind,'BR-6205' if kind=='RESERVE' else None,1,'Qualified maintenance inspection',depends_on)
    issue_op(oid);ack_op(oid)
    approve_op(oid,principal,'CONFIRM '+oid)
    return oid


def test_tentative_correction_does_not_bump_version_or_release_stock(env):
    i=create_case();old=approved(i);engine.execute(old,principal=OPERATOR)
    cid=begin(i)
    case=engine.get_incident(i)
    assert case['incident']['asset_id']=='P2' and case['incident']['version']==1
    assert case['corrections'][0]['state']=='PENDING'
    assert engine.get_op(old)['state']=='COMMITTED'
    assert env['client'].get('/state').json()['reservations'][0]['state']=='ACTIVE'
    with pytest.raises(DomainError):engine.propose(i,'RESERVE','SEAL-200')


def test_hold_blocks_already_approved_but_not_yet_sent_commit(env):
    i=create_case();old=approved(i)
    cid=begin(i)
    with pytest.raises(DomainError):engine.execute(old,principal=OPERATOR)
    engine.reject_correction(cid,OPERATOR)
    assert engine.execute(old,principal=OPERATOR)['state']=='COMMITTED'


def test_interrupted_readback_requires_fresh_complete_readback(env):
    i=create_case();cid=begin(i)
    issue_corr(cid,OPERATOR)
    ack_corr(cid,OPERATOR,interrupted=True)
    with pytest.raises(DomainError):confirm_corr(cid,OPERATOR,'CONFIRM '+cid)
    issue_corr(cid,OPERATOR)
    ack_corr(cid,OPERATOR)
    assert confirm_corr(cid,OPERATOR,'CONFIRM '+cid)['new_asset']=='P3'


def test_ambiguous_and_late_haan_fail(env):
    i=create_case();cid=begin(i)
    issue_corr(cid,OPERATOR);ack_corr(cid,OPERATOR)
    for reply in ('haan','haan nahi','yes no','CONFIRM COR-OTHER',''):
        with pytest.raises(DomainError):confirm_corr(cid,OPERATOR,reply)
    assert engine.get_incident(i)['incident']['asset_id']=='P2'


def test_expired_correction_keeps_hold_and_reject_is_explicit(env):
    i=create_case();op=approved(i);cid=begin(i)
    with open_db(env['db'],True) as db:
        db.execute('UPDATE correction SET expires_at=? WHERE id=?',((datetime.now(timezone.utc)-timedelta(minutes=2)).isoformat(),cid))
    with pytest.raises(DomainError):issue_corr(cid,OPERATOR)
    with pytest.raises(DomainError):engine.execute(op,principal=OPERATOR)
    assert engine.get_incident(i)['corrections'][0]['state']=='EXPIRED'
    engine.reject_correction(cid,OPERATOR)
    assert engine.get_incident(i)['incident']['version']==1
    assert engine.execute(op,principal=OPERATOR)['state']=='COMMITTED'


def test_unauthorized_role_cannot_use_another_session_readback(env):
    i=create_case();cid=begin(i)
    issue_corr(cid,OPERATOR)
    from server.auth import Principal
    other=Principal('operator','operator','second-session')
    with pytest.raises(DomainError):ack_corr(cid,other)
    ack_corr(cid,OPERATOR)
    with pytest.raises(DomainError):confirm_corr(cid,other,'CONFIRM '+cid)


def test_rejected_correction_preserves_existing_reservation(env):
    i=create_case();op=approved(i);engine.execute(op,principal=OPERATOR)
    cid=begin(i);engine.reject_correction(cid,OPERATOR)
    assert engine.get_op(op)['state']=='COMMITTED'
    assert env['client'].get('/state').json()['reservations'][0]['state']=='ACTIVE'


def test_confirmed_correction_reconciles_late_commit_and_releases(env):
    i=create_case();op=approved(i)
    assert engine.execute(op,'drop',principal=OPERATOR)['state']=='UNCONFIRMED'
    cid=begin(i)
    assert engine.get_op(op)['state']=='UNCONFIRMED'
    issue_corr(cid,OPERATOR);ack_corr(cid,OPERATOR)
    r=confirm_corr(cid,OPERATOR,'CONFIRM '+cid)
    assert r['new_version']==2
    assert engine.reconcile(op)['state']=='COMPENSATED'
    assert env['client'].get('/state').json()['reservations'][0]['state']=='RELEASED'


def test_unconfirmed_rejected_correction_keeps_late_commit(env):
    i=create_case();op=approved(i)
    assert engine.execute(op,'drop',principal=OPERATOR)['state']=='UNCONFIRMED'
    cid=begin(i);engine.reject_correction(cid,OPERATOR)
    assert engine.reconcile(op)['state']=='COMMITTED'
    assert env['client'].get('/state').json()['reservations'][0]['state']=='ACTIVE'


def test_tier3_held_even_when_operator_corrects_factual_identity(env):
    i=create_case();old=approved(i,'WORKORDER',principal=SUPERVISOR)
    assert engine.execute(old,principal=SUPERVISOR)['state']=='COMMITTED'
    result=confirm_correction(i,'P3',OPERATOR)
    assert result['new_asset']=='P3'
    assert engine.get_op(old)['state']=='INVALIDATED_HELD'
    assert env['client'].get('/state').json()['workorders'][0]['state']=='DRAFT'
    with pytest.raises(DomainError):engine.execute(old,principal=SUPERVISOR)
    new=engine.propose(i,'WORKORDER',description='Different pump')
    issue_op(new);ack_op(new);approve_op(new,SUPERVISOR,'CONFIRM '+new)
    with pytest.raises(DomainError):engine.execute(new,principal=SUPERVISOR)


def test_supervisor_confirmation_can_recover_tier3_workorder(env):
    i=create_case();old=approved(i,'WORKORDER',principal=SUPERVISOR)
    engine.execute(old,principal=SUPERVISOR)
    r=confirm_correction(i,'P3',SUPERVISOR)
    assert r['new_version']==2
    assert engine.get_op(old)['state']=='COMPENSATED'
    assert env['client'].get('/state').json()['workorders'][0]['state']=='CANCELLED'


def test_policy_keeps_irreversible_dependent_action_held(env):
    i=create_case();parent=approved(i);engine.execute(parent,principal=OPERATOR)
    wo=approved(i,'WORKORDER',depends_on=parent,principal=SUPERVISOR);engine.execute(wo,principal=SUPERVISOR)
    notify=approved(i,'NOTIFY',depends_on=wo,principal=SUPERVISOR);engine.execute(notify,principal=SUPERVISOR)
    confirm_correction(i,'P3',SUPERVISOR)
    assert engine.get_op(notify)['state']=='INVALIDATED_HELD'
    assert engine.get_op(wo)['state']=='INVALIDATED_HELD'
    assert engine.get_op(parent)['state']=='INVALIDATED_HELD'
    assert env['client'].get('/state').json()['reservations'][0]['state']=='ACTIVE'
    new=engine.propose(i,'RESERVE','BR-6307')
    issue_op(new);ack_op(new);approve_op(new,OPERATOR,'CONFIRM '+new)
    with pytest.raises(DomainError):engine.execute(new,principal=OPERATOR)
    assert engine.verify_audit()['valid']
