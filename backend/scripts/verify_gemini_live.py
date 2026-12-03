"""Opt-in real Live acceptance test, using exactly the production setup."""
import asyncio
import getpass
import os
import sys
import time
import wave
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import config as _config
from app.voice import genai_client, live_session_config, live_failure, private_close_reason

async def main():
    client = None
    stage = 'setup'
    try:
        client = genai_client(live=True)
        model = os.getenv('GEMINI_LIVE_MODEL', 'gemini-3.8-live')
        print('MODEL:', model)
        print('Testing full application setup, including safety instructions.')
        start = time.perf_counter()
        async with asyncio.timeout(60):
            async with client.aio.live.connect(model=model, config=live_session_config()) as session:
                print('PASS: Full application setup accepted')
                print('CONNECTION MS:', round((time.perf_counter()-start)*1000))
                stage = 'audio generation'
                await session.send_realtime_input(text='This is a fictional demonstration. Pump P-02, North Works, Tank A is tripping. Ask me to confirm the asset in one short sentence.')
                chunks = []
                size = 0
                first_audio = None
                sent = time.perf_counter()
                async for reply in session.receive():
                    content = reply.server_content
                    if not content:
                        continue
                    turn = content.model_turn
                    for part in (turn.parts or []) if turn else []:
                        inline = getattr(part, 'inline_data', None)
                        if inline and inline.data:
                            if first_audio is None:
                                first_audio = round((time.perf_counter()-sent)*1000)
                            size += len(inline.data)
                            if size > 2_880_000:
                                raise RuntimeError('Audio response exceeded test limit')
                            chunks.append(inline.data)
                if not chunks:
                    raise RuntimeError('No audio returned')
                # Keep output outside the repo; no transcript or credentials saved.
                import tempfile
                out = Path(tempfile.gettempdir()) / 'jalrakshak_live_test.wav'
                with wave.open(str(out), 'wb') as wav:
                    wav.setnchannels(1)
                    wav.setsampwidth(2)
                    wav.setframerate(24000)
                    wav.writeframes(b''.join(chunks))
                print('PASS: Live model returned actual audio')
                print('FIRST AUDIO MS:', first_audio)
                print('AUDIO BYTES:', size)
                print('WAV:', out)
                print('Browser microphone and hosted streaming still require verification.')
        return 0
    except Exception as exc:
        print('FAIL:', live_failure(exc, stage))
        print('PROVIDER REASON (redacted):', private_close_reason(exc))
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
