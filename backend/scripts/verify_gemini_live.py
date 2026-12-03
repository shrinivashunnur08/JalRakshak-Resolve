"""Opt-in one-request Gemini Live handshake check using the actual app client."""
import asyncio
import getpass
import os
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import config as _config
from app.voice import genai_client

async def main():
    client = None
    try:
        client = genai_client(live=True)
        start = time.perf_counter()
        async with asyncio.timeout(30):
            async with client.aio.live.connect(
                model=os.getenv('GEMINI_LIVE_MODEL', 'gemini-3.8-live'),
                config={'response_modalities':['AUDIO'],
                        'input_audio_transcription':{}, 'output_audio_transcription':{}}
            ) as session:
                if getattr(session, 'setup_complete', None) is None and getattr(session, 'session_id', None) is None:
                    # SDK property availability varies; the context manager has returned.
                    print('Live context opened; check audio in the browser separately.')
                print('PASS: Gemini Live connection opened')
                print('CONNECTION MS:', round((time.perf_counter()-start)*1000))
                print('Microphone input and audio response are not verified by this check.')
        return 0
    except Exception as exc:
        print('FAIL:', type(exc).__name__)
        status = getattr(getattr(exc,'response',None),'status_code',None)
        code = getattr(getattr(exc,'rcvd',None),'code',None)
        api_code = getattr(exc,'code',None)
        print('HTTP STATUS:', status if isinstance(status,int) else None)
        print('API CODE:', api_code if isinstance(api_code,int) else None)
        print('CLOSE CODE:', code if isinstance(code,int) else None)
        return 1
    finally:
        if client is not None:
            try: await client.aio.aclose()
            except Exception: pass
            try: client.close()
            except Exception: pass

if __name__ == '__main__':
    os.environ['JR_GEMINI_PROVIDER'] = 'developer'
    os.environ['GEMINI_API_KEY'] = getpass.getpass('Enter Gemini API key: ').strip()
    if not os.environ['GEMINI_API_KEY']:
        raise SystemExit('API key required.')
    raise SystemExit(asyncio.run(main()))
