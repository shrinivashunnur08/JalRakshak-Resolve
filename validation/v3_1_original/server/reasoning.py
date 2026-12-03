"""Grounded decision support. AI recommends inspection steps, never commits inventory.
Only real model responses use mode GEMINI_TEXT_REASONING.
"""
import json
import os
import re
import time
from . import engine
from .common import APPDB, open_db, DomainError, utc
from .gemini_config import select_route, create_client

RECOMMENDATIONS = {'INSPECT_MOUNTING_FIRST','INSPECT_ALIGNMENT','COLLECT_MORE_EVIDENCE','PREPARE_RESERVATION','ESCALATE'}


def _validated_result(data, allowed, evidence):
    if not isinstance(data,dict):raise ValueError('Expected structured JSON object')
    for key in ('summary','question'):
        if not isinstance(data.get(key),str) or not data[key].strip():raise ValueError('Missing '+key)
    citations=data.get('citations')
    if not isinstance(citations,list) or any(x not in allowed for x in citations):raise ValueError('Unknown cited source ID')
    hypotheses=data.get('hypotheses')
    if not isinstance(hypotheses,list) or len(hypotheses)>6:raise ValueError('Invalid hypotheses')
    for h in hypotheses:
        if not isinstance(h,dict) or not isinstance(h.get('assessment'),str) or not isinstance(h.get('name'),str):raise ValueError('Invalid hypothesis object')
        if any(x not in allowed for x in h.get('source_ids',[])):raise ValueError('Unknown cited source in hypothesis')
    rec=data.get('recommended_step')
    if rec not in RECOMMENDATIONS:raise ValueError('Unknown recommendation')
    if rec!='COLLECT_MORE_EVIDENCE' and not citations:raise ValueError('Recommendation lacks citations')
    # Conservative number check excludes source IDs (they are not verbal explanations).
    original=json.dumps(evidence,ensure_ascii=False)
    permitted=set(re.findall(r'\b\d+(?:\.\d+)?\b',original))
    generated=' '.join([data['summary'],data['question']]+[h['assessment'] for h in hypotheses])
    if set(re.findall(r'\b\d+(?:\.\d+)?\b',generated))-permitted:
        raise ValueError('Unsupported numerical claim')
    return data


def analyze(incident_id, use_ai=True):
    case=engine.get_incident(incident_id)['incident']
    version=case['version']
    fingerprint=engine.evidence_snapshot(incident_id)
    sources=[{'id':d['id'],'title':d['title'],'section':d['section'],'kind':d['kind'],'content':d['content'],'simulated':True}
             for d in engine.list_docs(case['asset_id'])]
    plan=engine.impact_plan(case['asset_id'])
    evidence={'asset':case['asset_id'],'asset_feed':case['asset_feed'],'symptoms':case['symptoms'],
              'sources':sources,'plan':plan}
    hypotheses=[{'name':'Bearing wear or alignment','assessment':'Possible, not confirmed','source_ids':[d['id'] for d in sources if d['kind']=='manual'][:1]},
                {'name':'Loose mounting','assessment':'Prior Pump 3 mounting fault is relevant background, not proof','source_ids':[d['id'] for d in sources if d['id']=='WO-184']}]
    output={'mode':'OFFLINE_RULE_PREVIEW',
      'summary':f"{case['asset_name']}: simulated evidence does not establish a diagnosis. Inspect with a qualified technician before choosing replacement parts.",
      'question':'Can you confirm the pump label and check the mounting before reserving a bearing?',
      'recommended_step':'INSPECT_MOUNTING_FIRST', 'hypotheses':hypotheses,
      'citations':[x['id'] for x in sources[:6]],'sources':sources,'plan':plan,
      'known':['Registered asset and compatible parts are deterministic simulated records'],
      'suggested':['Inspect mounting and alignment before assuming a bearing failure'],
      'uncertain':['Actual mechanical root cause is unknown'],
      'limitations':['All operational records simulated','No verified diagnosis','No physical pump control']}
    credentials=select_route().configured
    if use_ai and credentials:
        try:
            from google import genai
            route=select_route()
            client=create_client(route)
            instructions={'role':'Grounded Hindi/Hinglish rural water-operations decision-support; never claim a confirmed diagnosis',
              'incident':evidence,
              'requirements':['Analyze Hindi/Hinglish symptoms against the English record content, including irrelevant distractors.',
                 'Prefer inspection-first when conflicting records do not justify a part replacement.',
                 'Treat old tickets as context, not a diagnosis.', 'Only cite real provided source IDs and quote no invented numbers.',
                 'Answer JSON: summary, question, recommended_step, citations, hypotheses [{name,assessment,source_ids}].',
                 'recommended_step MUST be one of INSPECT_MOUNTING_FIRST, INSPECT_ALIGNMENT, COLLECT_MORE_EVIDENCE, PREPARE_RESERVATION, ESCALATE.',
                 'No physical pump actuation or operational certainty.']}
            start=time.monotonic()
            active_model=route.model_reasoning
            response=client.models.generate_content(model=active_model,
              contents=json.dumps(instructions,ensure_ascii=False),config={'response_mime_type':'application/json','temperature':0.1})
            verified=_validated_result(json.loads(response.text),{s['id'] for s in sources},evidence)
            output.update({k:verified[k] for k in ('summary','question','recommended_step','hypotheses','citations')})
            output['mode']='GEMINI_TEXT_REASONING'
            output['reasoning_ms']=round((time.monotonic()-start)*1000)
            output['reasoning_model']=active_model
            usage=getattr(response,'usage_metadata',None)
            if usage is not None:
                for attr,metric in (('prompt_token_count','gemini_input_tokens'),('candidates_token_count','gemini_output_tokens')):
                    value=getattr(usage,attr,None)
                    if value is not None:
                        output[metric]=int(value)
                        engine.record_metric(metric,float(value),{'model':active_model,'measured':True,'source':'text_reasoning'})
            engine.record_metric('reasoning_ms',output['reasoning_ms'],{'model':active_model,'measured':True})
        except Exception as exc:
            output['mode']='OFFLINE_RULE_PREVIEW'
            output['reasoning_error']='Gemini failed or its output failed validation: '+str(exc)[:180]
    current=engine.get_incident(incident_id)['incident']
    if current['version']!=version or engine.evidence_snapshot(incident_id)!=fingerprint:
        output['stale']=True
        output['mode']='STALE_RESULT'
        output['analysis_id']=None
        output['note']='Facts changed during analysis. Rerun; this result cannot authorize a proposal.'
        return output
    aid=engine.uid('ANL')
    with open_db(APPDB,True) as db:
        db.execute('INSERT INTO reasoning_snapshot VALUES(?,?,?,?,?,?,?)',(aid,incident_id,version,fingerprint,output['mode'],output['recommended_step'],utc()))
    output.update({'analysis_id':aid,'incident_version':version,'evidence_snapshot_hash':fingerprint,'stale':False})
    return output
