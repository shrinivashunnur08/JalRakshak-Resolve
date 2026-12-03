"""Evidence and descriptive condition monitoring, with explicit optional Gemini critique.

Neither text models nor heuristic analysis has action authority.
"""
import json
import math
import os
import statistics
from fastapi import HTTPException
from .db import connection


def evidence_search(query='', model=None, limit=10):
    terms = [x.lower() for x in query.strip().split() if len(x)>2]
    with connection() as db:
        rows=[dict(r) for r in db.execute('SELECT * FROM knowledge ORDER BY id')]
    matches=[]
    for row in rows:
        if model and row['asset_model'] not in (model,'ALL'):
            continue
        hay=(row['title']+' '+row['content']).lower()
        score=sum(hay.count(term) for term in terms)
        if not terms or score:
            matches.append((score,row))
    matches.sort(key=lambda x:(-x[0],x[1]['id']))
    return [r for _,r in matches[:limit]]


def incident_evidence(inc_id):
    with connection() as db:
        row=db.execute('''SELECT i.*,a.model,a.site,a.tank FROM incidents i
             JOIN assets a ON a.id=i.asset_id WHERE i.id=?''',(inc_id,)).fetchone()
    if not row:
        raise HTTPException(404,'Incident not found')
    text=(row['description'] or '').lower()
    keywords=[k for k in ('vibration','bearing','trip','motor','pump','noise','heat','temperature') if k in text]
    matches=evidence_search(' '.join(keywords),row['model'])
    if not matches:
        matches=evidence_search('',row['model'])
    return {'incident_id':inc_id,'asset_id':row['asset_id'],'asset_model':row['model'],
            'description':row['description'],'evidence':matches,'provenance':'FICTIONAL_LOCAL_KNOWLEDGE'}


def local_triage(inc_id):
    context=incident_evidence(inc_id)
    description=context['description'].lower()
    cues=[]
    if 'vibrat' in description or 'noise' in description:
        cues.append('Recorded vibration/noise warrants an on-site mechanical inspection; not a confirmed bearing defect.')
    if 'trip' in description:
        cues.append('Record actual trip codes and power conditions before inferring an electrical cause.')
    if not cues:
        cues.append('Insufficient symptom specificity for a cause; collect field observations and instrument readings.')
    return {'source':'DETERMINISTIC_LOCAL', 'not_a_diagnosis':True,
            'incident_id':inc_id,'cues':cues,
            'evidence_refs':[item['id'] for item in context['evidence']],
            'uncertainty':'Causes are unverified. Manual and sensor data are simulated or user-entered.',
            'next_step':'Confirm asset identity, site, and physical observations with authorized field staff.',
            'action_authority':False}


def gemini_available():
    if os.getenv('JR_GEMINI_PROVIDER','vertex').lower() == 'developer':
        return bool(os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY'))
    return bool(os.getenv('GOOGLE_CLOUD_PROJECT') and not os.getenv('GOOGLE_CLOUD_PROJECT','').startswith('YOUR_') and os.getenv('GOOGLE_CLOUD_LOCATION'))


def gemini_critique(inc_id, consent):
    if not consent:
        raise HTTPException(422,'Explicit permission to send this fictional incident to Gemini is required')
    if not gemini_available():
        raise HTTPException(503,'GEMINI_API_KEY is not configured')
    try:
        from google import genai
    except ImportError as exc:
        raise HTTPException(503,'Optional google-genai dependency not installed') from exc
    context=incident_evidence(inc_id)
    model=os.getenv('GEMINI_MODEL','gemini-2.5-flash')
    prompt={
      'task':'Return only a JSON object with fields: hypotheses (list of max 3 strings), missing_evidence (list), recommended_read_only_checks (list), evidence_refs (list of supplied IDs), uncertainty (string). Never claim confirmation and never authorize or execute actions.',
      'asset_id':context['asset_id'],'description':context['description'],
      'sources':[{'id':x['id'],'content':x['content'],'provenance':x['provenance']} for x in context['evidence']]
    }
    try:
        from .voice import genai_client
        client=genai_client()
        output=client.models.generate_content(
            model=model,
            contents=json.dumps(prompt),
            config={'response_mime_type':'application/json','temperature':0.1},
        )
        parsed=json.loads(output.text or '{}')
        if not isinstance(parsed,dict):raise ValueError('Non-object response')
        known={x['id'] for x in context['evidence']}
        safe_refs=[x for x in parsed.get('evidence_refs',[]) if isinstance(x,str) and x in known]
        return {
          'source':'GEMINI_OPTIONAL_UNVERIFIED', 'model':model,
          'hypotheses':parsed.get('hypotheses',[])[:3] if isinstance(parsed.get('hypotheses'),list) else [],
          'missing_evidence':parsed.get('missing_evidence',[])[:6] if isinstance(parsed.get('missing_evidence'),list) else [],
          'recommended_read_only_checks':parsed.get('recommended_read_only_checks',[])[:6] if isinstance(parsed.get('recommended_read_only_checks'),list) else [],
          'evidence_refs':safe_refs, 'uncertainty':parsed.get('uncertainty','AI output unverified.'),
          'action_authority':False,
          'notice':'Gemini output is a proposal requiring human verification, not an equipment diagnosis or tool confirmation.'
        }
    except (ValueError,KeyError,TypeError) as exc:
        raise HTTPException(502,f'Gemini output validation failed: {type(exc).__name__}') from exc
    except HTTPException: raise
    except Exception as exc:
        raise HTTPException(502,f'Gemini request failed: {type(exc).__name__}; check key, model, quota and network') from exc


def sensor_insights(asset_id):
    with connection() as db:
        asset=db.execute('SELECT * FROM assets WHERE id=?',(asset_id,)).fetchone()
        if not asset:raise HTTPException(404,'Unknown asset')
        rows=[dict(x) for x in db.execute('''SELECT * FROM sensor_readings WHERE asset_id=?
              ORDER BY measured_at ASC,id ASC LIMIT 1000''',(asset_id,))]
    values=[x['vibration_mm_s'] for x in rows]
    result={'asset_id':asset_id,'sample_count':len(rows),'latest':rows[-1] if rows else None,
            'trend':rows[-30:],'mode':'NOT_ENOUGH_DATA','predictive_model_validated':False,
            'notice':'These are user-entered or integrated measurements. No calibrated failure probability is asserted.'}
    if len(values)<8:
        result['notice']='Need at least 8 readings for simple descriptive deviation check. No predictive model trained.'
        return result
    baseline=values[:-1]
    avg=statistics.mean(baseline)
    sigma=statistics.stdev(baseline) if len(baseline)>1 else 0
    delta=values[-1]-avg
    zscore=delta/sigma if sigma>0 else None
    result.update({'mode':'DESCRIPTIVE_ONLY','baseline_mean':round(avg,3),
                   'baseline_stddev':round(sigma,3),
                   'zscore':round(zscore,2) if zscore is not None and math.isfinite(zscore) else None,
                   'potential_deviation':abs(zscore)>=3 if zscore is not None else abs(delta)>0.5,
                   'notice':'Simple local 3-sigma deviation screening; not a calibrated prediction or safety threshold.'})
    return result
