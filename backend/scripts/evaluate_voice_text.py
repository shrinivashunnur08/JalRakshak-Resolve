"""Synthetic language/noise normalization benchmark; NOT measured Gemini ASR accuracy."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.agents import evaluate_text
SAMPLES=[
 ('Pump 2 trip ho raha hai, vibration high',['P-02']),
 ('pump-3 tank b vibration',['P-03']),
 ('Pump 2 no, correction to Pump 3',['P-02','P-03']),
 ('pump two sounds odd',[]),
 ('पंप तीन बंद है',[]),
 ('P02 vibration', ['P-02']),
 ('no pump specified',[]),
]
def main():
 passed=0
 for text,expected in SAMPLES:
  found=evaluate_text(text)['asset_mentions_unverified']
  success=found==expected;passed+=success
  print(('PASS' if success else 'FAIL'),repr(text),'->',found)
 print(f'SYNTHETIC TEXT PARSER: {passed}/{len(SAMPLES)}; NOT a Live ASR or field-noise score.')
 return int(passed!=len(SAMPLES))
if __name__=='__main__':raise SystemExit(main())
