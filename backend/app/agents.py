"""Evidence-grounded specialist review; deterministic mock specialists only.

This baseline is NOT multiple running Gemini agents. Human verification is required.
It records an explicit separation of responsibilities for later independent models.
"""
import re
from .intelligence import incident_evidence, local_triage
from .workflow import get_case


def evaluate_text(text):
    """Trace noisy text normalization opportunities without inventing confirmed IDs."""
    normalized = re.sub(r'\s+', ' ', text.strip())
    pattern = re.findall(r'\b(?:pump|p)\s*[-:]?\s*([0-9]{1,2})\b', normalized, re.I)
    mentions = sorted({'P-'+x.zfill(2) for x in pattern})
    mixed = bool(re.search(r'\b(ho raha|nahi|hai|paani|band)\b', normalized.lower()))
    return {'asset_mentions_unverified':mentions,
            'requires_readback': len(mentions)!=1,
            'hinglish_detected_heuristically':mixed,
            'do_not_assume_transcript_correct':True}


def agent_review(incident_id):
    case = get_case(incident_id)
    ctx = incident_evidence(incident_id)
    triage = local_triage(incident_id)
    inc = case['incident']
    active = next((r for r in case['reservations'] if r['state']=='ACTIVE'),None)
    proposed = next((p for p in case['proposals'] if p['state']=='PROPOSED'),None)
    return {
        'source':'DETERMINISTIC_SPECIALIST_SCAFFOLD','model_agents_running':False,
        'incident_id':incident_id,'version':inc['version'],
        'specialists':[
            {'name':'Voice interpretation','read_only':True,
             'finding':evaluate_text(inc['description'])},
            {'name':'Evidence reviewer','read_only':True,
             'finding':{'source_ids':[e['id'] for e in ctx['evidence']],
               'source_provenance':[e['provenance'] for e in ctx['evidence']]}},
            {'name':'Diagnosis support','read_only':True,
             'finding':{'cues':triage['cues'],'uncertainty':triage['uncertainty']}},
            {'name':'Planning analyst','read_only':True,
             'finding':{'asset_id':inc['asset_id'],'pending_proposal_id':proposed['id'] if proposed else None,
               'approval_required':True}},
            {'name':'Recovery watchdog','read_only':True,
             'finding':{'active_local_reservation':active['id'] if active else None,
               'correction_requires_compensation':bool(active),
               'new_approval_required_after_asset_change':True}},
        ],
        'action_authority':False,
        'notice':'These are inspectable deterministic specialist analyses, not independent autonomous Gemini agents.'
    }
