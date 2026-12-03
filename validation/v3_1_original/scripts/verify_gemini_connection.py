r"""Optional network check of Gemini Live / reasoning route. No secrets printed.

Run from the repo root (Windows CMD):
.venv\Scripts\python.exe scripts\verify_gemini_connection.py --mode live
.venv\Scripts\python.exe scripts\verify_gemini_connection.py --mode reasoning

A Live handshake alone does not prove speech, transcription or tool execution.
"""
import argparse, asyncio, importlib.metadata, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT/'.env')
except ImportError:
    pass
from server.gemini_config import select_route, create_client, GeminiConfigurationError

async def verify(mode):
    route=select_route()
    if not route.configured:
        print('NOT VERIFIED: No Gemini credentials configured. Use .env; never paste keys into reports.')
        return 2
    try:
        from google.genai import types
        client=create_client(route)
    except (ImportError, GeminiConfigurationError, TypeError) as exc:
        print('CLIENT SETUP FAILED:',type(exc).__name__,str(exc)[:350]);return 2
    sdk_version=importlib.metadata.version('google-genai')
    print('ROUTE:',route.provider,'| API VERSION:',route.api_version,'| SDK:',sdk_version)
    try:
        if mode=='live':
            cfg=types.LiveConnectConfig(response_modalities=[types.Modality.AUDIO],system_instruction='You are a concise technical assistant.')
            async with client.aio.live.connect(model=route.model_live,config=cfg):
                print('LIVE HANDSHAKE PASSED | MODEL:',route.model_live)
                print('PENDING: real microphone/audio output, tool calls, interrupts and reconnects.')
        else:
            response=client.models.generate_content(model=route.model_reasoning, contents='Answer only the word READY.')
            answer=(response.text or '').strip()
            if not answer:raise RuntimeError('Empty reasoning response')
            print('REASONING RESPONSE PASSED | MODEL:',route.model_reasoning)
            print('NON-SECRET RESPONSE:',answer[:80])
            print('PENDING: grounded reasoning and tool-proposal validation.')
        return 0
    except Exception as exc:
        message=str(exc).replace('\n',' ')[:400]
        print(('LIVE' if mode=='live' else 'REASONING')+' CHECK FAILED:',type(exc).__name__,message)
        print('Check model availability, account/region permissions and API version. HTTP 404 alone is not a confirmed root cause.')
        return 1
    finally:
        # SDK construction is sync; async client may own resources.
        try:await client.aio.aclose()
        except Exception:pass
        try:client.close()
        except Exception:pass

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--mode',choices=['live','reasoning'],default='live')
    args=parser.parse_args()
    raise SystemExit(asyncio.run(verify(args.mode)))
