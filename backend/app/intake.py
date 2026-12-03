"""Read-only speech/text interpretation for asset read-back, not a confirmed diagnosis.

Deterministic guard before any Gemini text reaches the operation workflow.
No inventory, work order, approval, or incident writes are possible here.
"""
import re
import unicodedata
from .db import connection

NUM_WORDS = {
    'one':'01', 'ek':'01', 'एक':'01', '१':'01', '१':'01',
    'two':'02', 'do':'02', 'दो':'02', '२':'02',
    'three':'03', 'teen':'03', 'तीन':'03', '३':'03',
    'four':'04', 'char':'04', 'chaar':'04', 'चार':'04', '४':'04',
}
CORRECTION = re.compile(r'\b(correct(?:ion|ed)?|actually|instead|rather|nahi|nahin|galat|wrong)\b|नहीं|नाही|चुकीच|गलत', re.I)
LABEL = r'(?:pump|pmp|motor|पंप|पम्प|पम्प|पंपा|पम्पाचा)'
PATTERN = re.compile(rf'(?<![\w]){LABEL}\s*[-:]?\s*(0?[1-9]|[1-9][0-9]|one|two|three|four|ek|do|teen|char|chaar|एक|दो|तीन|चार|१|२|३|४)(?![\w])', re.I)
CODE = re.compile(r'\bP[- ]?0?([1-9]|[1-9][0-9])\b', re.I)


def interpret(text: str):
    text = unicodedata.normalize('NFKC', text or '').strip()
    if not text or len(text) > 1000:
        raise ValueError('Transcript must contain 1–1000 characters')
    mentions=[]
    for match in PATTERN.finditer(text):
        raw=match.group(1).lower()
        number=NUM_WORDS.get(raw,raw.zfill(2))
        mentions.append('P-'+number)
    for match in CODE.finditer(text):
        mentions.append('P-'+match.group(1).zfill(2))
    unique=list(dict.fromkeys(mentions))
    with connection() as db:
        registry={r['id']:dict(r) for r in db.execute('SELECT * FROM assets')}
    valid=[registry[x] for x in unique if x in registry]
    unrecognized=[x for x in unique if x not in registry]
    corrective=bool(CORRECTION.search(text))
    return {
        'source':'UNVERIFIED_OPERATOR_TRANSCRIPT',
        'text':text,
        'asset_mentions':unique,
        'candidate_asset_id':unique[0] if len(unique)==1 and unique[0] in registry else None,
        'candidate_details':valid[0] if len(unique)==1 and valid else None,
        'known_assets':valid,
        'unknown_assets':unrecognized,
        'correction_indicated':corrective,
        'requires_readback':True,
        'readback_confirmed':False,
        'can_commit_operation':False,
        'advice': ('Multiple or ambiguous equipment mentions. Clarify current pump ID with site/tank read-back.'
            if len(unique)!=1 else 'Operator must confirm equipment ID, site and supply group before any action.'),
        'notice':'Transcript is untrusted; does not create incidents, reservations or approvals.'
    }
