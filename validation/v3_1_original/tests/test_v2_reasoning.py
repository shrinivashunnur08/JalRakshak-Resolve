from conftest import issue_op,ack_op,approve_op,issue_corr,ack_corr,confirm_corr,challenge_code
"""Version and source snapshot validation for Gemini-originated proposal decisions."""
import pytest
from server import engine,reasoning
from server.common import DomainError,open_db
from server.live import execute_tool
from conftest import OPERATOR


def test_grounded_offline_preview_is_explicit_and_distractor_present(env):
    i=engine.new_incident('P3','Pump 3 vibration high, motor garam lag raha hai')
    r=reasoning.analyze(i,use_ai=False)
    assert r['mode']=='OFFLINE_RULE_PREVIEW'
    assert r['analysis_id']
    assert r['recommended_step']=='INSPECT_MOUNTING_FIRST'
    ids={x['id'] for x in r['sources']}
    assert {'MAN-P03-4.2','WO-184','WO-037','SENSOR-P03'}.issubset(ids)


def test_unknown_citation_and_unsupported_numbers_fail_validation():
    base={'summary':'Inspect the pump','question':'Check mounts?',
      'recommended_step':'INSPECT_MOUNTING_FIRST','citations':['MAN-P03-4.2'],
      'hypotheses':[{'name':'Loose mounts','assessment':'Possible','source_ids':['WO-184']}]}
    evidence={'sources':[{'id':'MAN-P03-4.2','content':'No measurements'}]}
    assert reasoning._validated_result(base,{'MAN-P03-4.2','WO-184'},evidence)['recommended_step']=='INSPECT_MOUNTING_FIRST'
    with pytest.raises(ValueError):reasoning._validated_result({**base,'citations':['IMAGINARY']},{'MAN-P03-4.2','WO-184'},evidence)
    with pytest.raises(ValueError):reasoning._validated_result({**base,'summary':'90% certain'},{'MAN-P03-4.2','WO-184'},evidence)


def test_stale_analysis_cannot_create_proposal_even_with_same_incident_version(env):
    i=engine.new_incident('P2','Repeated vibration')
    result=reasoning.analyze(i,use_ai=False)
    with open_db(env['db'],True) as db:db.execute("UPDATE knowledge SET content=content||' updated' WHERE id='MAN-P02-4.2'")
    with pytest.raises(DomainError):engine.propose(i,'RESERVE','BR-6205',analysis_id=result['analysis_id'])
    assert engine.get_incident(i)['operations']==[]


def test_stale_version_cannot_create_proposal(env):
    i=engine.new_incident('P2','Repeated vibration')
    result=reasoning.analyze(i,use_ai=False)
    from conftest import confirm_correction
    confirm_correction(i,'P3',OPERATOR)
    with pytest.raises(DomainError):engine.propose(i,'RESERVE','BR-6307',analysis_id=result['analysis_id'])


def test_live_voice_cannot_misrepresent_offline_preview_as_real_gemini(env):
    i=engine.new_incident('P2','Repeated vibration')
    analysis=reasoning.analyze(i,use_ai=False)
    r=execute_tool('draft_reservation',{'incident_id':i,'part_id':'BR-6205','qty':1,'analysis_id':analysis['analysis_id']},OPERATOR)
    assert 'error' in r
    assert engine.get_incident(i)['operations']==[]


def test_analysis_from_other_incident_rejected(env):
    i=engine.new_incident('P2','Repeated vibration');j=engine.new_incident('P2','Another case')
    result=reasoning.analyze(i,use_ai=False)
    with pytest.raises(DomainError):engine.propose(j,'RESERVE','BR-6205',analysis_id=result['analysis_id'])
