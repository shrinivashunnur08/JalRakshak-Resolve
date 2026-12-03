"""Opt-in paid network check: no equipment actions, records or secrets in output."""
import sys,os,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app import config as _config
from app.voice import genai_client,live_credentials_ready

def main():
 if not live_credentials_ready():
  print('SKIP: Missing provider credentials or project/location. See docs/GOOGLE_CLOUD_CREDITS.md');return 2
 try:
  client=genai_client()
  start=time.perf_counter()
  response=client.models.generate_content(model=os.getenv('GEMINI_MODEL','gemini-2.5-flash'),
        contents='Reply with exactly: JALRAKSHAK_VERIFIED')
  duration=round(1000*(time.perf_counter()-start))
  text=(response.text or '').strip()
  print('RESPONSE RECEIVED:',repr(text[:100]));print('WALL TIME MS:',duration)
  if 'JALRAKSHAK_VERIFIED' not in text:
   print('FAIL: expected marker absent');return 1
  print('PASS: Text Gemini API reachable. Live audio is NOT verified by this test.');return 0
 except Exception as exc:
  print('FAIL:',type(exc).__name__,str(exc)[:250]);return 1
if __name__=='__main__':raise SystemExit(main())
