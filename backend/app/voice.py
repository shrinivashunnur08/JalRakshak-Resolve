"""Authenticated browser <-> Google Gemini Live raw PCM bridge.

Experimental integration: requires explicit user consent, Google credentials and
model access. It cannot execute any tools or change operational records.
Audio input: PCM16 mono 16kHz. Audio output: PCM16 mono 24kHz.
"""
import asyncio
import base64
import json
import os
import logging
import re
from importlib.metadata import version

from fastapi import WebSocket, WebSocketDisconnect
from .auth import COOKIE_NAME, token_hash, utc_iso
from .db import connection


VOICE_INSTRUCTION = (
    "You are the JalRakshak Resolve voice reporting assistant for fictional water-pump incidents. "
    "Respond briefly in the operator's language (English, Hindi or Hinglish when you can). "
    "Ask for read-back confirmation including pump ID and site. "
    "Never claim that any inventory reservation, work order, technician notification, "
    "equipment shutdown or restart took place. You cannot execute tools; you are not "
    "authorized to change operational state. Do not infer that a misheard pump ID is true. "
    "When corrected, explicitly acknowledge uncertainty and request a new confirmation. "
    "Do not give specific live electrical safety instructions."
)


def gemini_provider():
    return os.getenv('JR_GEMINI_PROVIDER', 'vertex').strip().lower()


def developer_key():
    return (os.getenv('GEMINI_API_KEY', '').strip() or
            os.getenv('GOOGLE_API_KEY', '').strip())


def configured_live_model():
    default = 'gemini-3.8-live' if gemini_provider() == 'developer' else 'gemini-live-2.5-flash-native-audio'
    return os.getenv('GEMINI_LIVE_MODEL', default).strip()


def live_credentials_ready():
    provider = gemini_provider()
    if provider == 'developer':
        return bool(developer_key())
    return bool(os.getenv('GOOGLE_CLOUD_PROJECT') and not os.getenv('GOOGLE_CLOUD_PROJECT','').startswith('YOUR_') and os.getenv('GOOGLE_CLOUD_LOCATION'))


def genai_client(*, live=False):
    from google import genai
    provider = gemini_provider()
    if provider == 'developer':
        options = {}
        if live:
            # Live is still on v1beta; SDK 3 defaults Developer API to v1.
            # Explicit host without trailing slash avoids malformed WS paths.
            options['http_options'] = {'api_version': 'v1beta',
                                       'base_url': 'https://generativelanguage.googleapis.com'}
        if not developer_key():
            raise ValueError('Gemini Developer API key is missing')
        return genai.Client(vertexai=False, api_key=developer_key(), **options)
    if provider != 'vertex':
        raise ValueError('Unsupported JR_GEMINI_PROVIDER')
    return genai.Client(vertexai=True, project=os.environ['GOOGLE_CLOUD_PROJECT'],
                        location=os.environ['GOOGLE_CLOUD_LOCATION'])


def live_session_config():
    """One setup contract for the real bridge and the acceptance probe."""
    from google.genai import types
    return types.LiveConnectConfig(
        response_modalities=['AUDIO'],
        system_instruction=types.Content(parts=[types.Part(text=VOICE_INSTRUCTION)]),
        input_audio_transcription=types.AudioTranscriptionConfig(),
        output_audio_transcription=types.AudioTranscriptionConfig(),
    )


def live_failure(exc, stage):
    """Classify close codes; never publish raw provider messages or credentials."""
    status = getattr(getattr(exc, 'response', None), 'status_code', None)
    code = getattr(getattr(exc, 'rcvd', None), 'code', None)
    api = getattr(exc, 'code', None)
    if not isinstance(code, int) and isinstance(api, int) and 1000 <= api <= 4999:
        code = api
    if isinstance(status, int):
        detail = f'HTTP {status}'
    elif isinstance(code, int):
        detail = f'WS {code}'
    elif isinstance(api, int):
        detail = f'API {api}'
    else:
        detail = type(exc).__name__
    return f'{stage}: {detail}'


def private_close_reason(exc):
    """Redact provider reasons for local probes and private setup-only logs."""
    reason = getattr(getattr(exc, 'rcvd', None), 'reason', None)
    if not reason:
        reason = getattr(exc, 'message', None)
    if not isinstance(reason, str):
        return '(no close reason supplied)'
    for key in ('GEMINI_API_KEY', 'GOOGLE_API_KEY'):
        secret = os.getenv(key)
        if secret and secret.strip():
            reason = reason.replace(secret, '[redacted]').replace(secret.strip(), '[redacted]')
    reason = re.sub(r'AIza[0-9A-Za-z_-]+', '[redacted]', reason)
    reason = re.sub(r'https?://\S+|wss?://\S+', '[URL redacted]', reason)
    reason = re.sub(r'(?i)(bearer\s+|api[_ -]?key[=: ]+|token[=: ]+)\S+', r'\1[redacted]', reason)
    return ' '.join(reason.split())[:500]


async def serve_voice(ws: WebSocket):
    origin = ws.headers.get('origin', '')
    allowed = {'http://127.0.0.1:5173','http://localhost:5173',
               'http://127.0.0.1:8000','http://localhost:8000'}
    if os.getenv('JR_ALLOWED_ORIGIN'):
        allowed.add(os.environ['JR_ALLOWED_ORIGIN'])
    if origin not in allowed:
        await ws.close(code=1008, reason='Untrusted origin')
        return
    raw = ws.cookies.get(COOKIE_NAME)
    if not raw:
        await ws.close(code=1008, reason='Login required')
        return
    with connection() as db:
        row = db.execute('''SELECT s.csrf_token FROM sessions s JOIN users u ON u.id=s.user_id
              WHERE s.token_hash=? AND u.active=1 AND s.expires_at>?''',
              (token_hash(raw), utc_iso())).fetchone()
    if row is None:
        await ws.close(code=1008, reason='Session expired')
        return

    await ws.accept()
    try:
        first = await asyncio.wait_for(ws.receive_json(), timeout=12)
    except (asyncio.TimeoutError, ValueError, WebSocketDisconnect):
        await ws.close(code=1008, reason='Session handshake failed')
        return
    import secrets
    if (first.get('type') != 'start' or first.get('consent') is not True or
        not secrets.compare_digest(str(first.get('csrf', '')), row['csrf_token'])):
        await ws.close(code=1008, reason='Consent or CSRF required')
        return
    if not live_credentials_ready():
        await ws.send_json({'type':'error','message':'Google Gemini Live not configured. See docs/GOOGLE_CLOUD_CREDITS.md.'})
        await ws.close(code=1011)
        return
    try:
        from google.genai import types
    except ImportError:
        await ws.send_json({'type':'error','message':'Install backend/requirements-gemini.txt first.'})
        await ws.close(code=1011)
        return
    model = configured_live_model()
    client = None
    stage = 'setup'

    async def from_browser(session):
        while True:
            message = await ws.receive_json()
            kind = message.get('type')
            if kind == 'audio':
                packet = base64.b64decode(message.get('pcm_base64',''), validate=True)
                if len(packet) > 32768 or len(packet) % 2:
                    raise ValueError('Invalid PCM audio packet')
                await session.send_realtime_input(audio=types.Blob(data=packet,
                                    mime_type='audio/pcm;rate=16000'))
            elif kind == 'audio_end':
                await session.send_realtime_input(audio_stream_end=True)
            elif kind == 'stop':
                return
            else:
                raise ValueError('Unexpected voice message')

    async def from_gemini(session):
        async for reply in session.receive():
            content = reply.server_content
            if not content:
                continue
            if content.interrupted:
                await ws.send_json({'type':'interrupted'})
            if getattr(content, 'input_transcription', None):
                value = getattr(content.input_transcription, 'text', None)
                if value:
                    await ws.send_json({'type':'input_transcription','text':value})
            if getattr(content, 'output_transcription', None):
                value = getattr(content.output_transcription, 'text', None)
                if value:
                    await ws.send_json({'type':'output_transcription','text':value})
            if content.model_turn:
                for part in content.model_turn.parts or []:
                    inline = getattr(part, 'inline_data', None)
                    if inline and inline.data:
                        await ws.send_json({'type':'audio','pcm_base64':base64.b64encode(inline.data).decode('ascii'),
                                            'rate':24000})
                    elif getattr(part,'text',None):
                        await ws.send_json({'type':'text','text':part.text})
            if getattr(content, 'turn_complete', False):
                await ws.send_json({'type':'turn_complete'})

    try:
        # Never print a credential, request payload, audio, or transcript.
        safe_model = model if re.fullmatch(r'(?:models/)?gemini-[a-zA-Z0-9._-]{1,90}', model) else '[invalid/unrecognized]'
        provider = gemini_provider()
        safe_provider = provider if provider in ('developer', 'vertex') else '[invalid]'
        logging.getLogger(__name__).warning(
            'JR_LIVE_SETUP provider=%s model=%s sdk=%s key_present=%s commit=%s',
            safe_provider, safe_model, version('google-genai'), bool(developer_key()),
            os.getenv('RENDER_GIT_COMMIT', 'local')[:12])
        client = genai_client(live=True)
        config = live_session_config()
        async with client.aio.live.connect(model=model, config=config) as session:
            stage = 'stream'
            await ws.send_json({'type':'ready','model':model,
                 'notice':'Read-only Gemini audio. No operational tools or side effects.'})
            tasks = [asyncio.create_task(from_browser(session)),asyncio.create_task(from_gemini(session))]
            done,pending = await asyncio.wait(tasks,return_when=asyncio.FIRST_COMPLETED)
            for task in pending: task.cancel()
            await asyncio.gather(*pending, return_exceptions=True)
            for task in done:
                try: task.result()
                except (WebSocketDisconnect,asyncio.CancelledError): pass
    except (WebSocketDisconnect,asyncio.CancelledError):
        return
    except Exception as exc:
        try:
            details = live_failure(exc, stage)
            logging.getLogger(__name__).warning('Gemini Live %s', details)
            # At setup, no user audio or transcript has been transmitted yet.
            # Only the sanitized provider close reason is logged to the private
            # service log. Never return provider internals to browser clients.
            if stage == 'setup':
                logging.getLogger(__name__).warning(
                    'JR_LIVE_REJECTION %s reason=%s', details, private_close_reason(exc))
            await ws.send_json({'type':'error','message':f'Gemini Live failed ({details}). Reconnect after checking configuration.'})
        except RuntimeError:
            pass
    finally:
        if client is not None:
            try:
                await client.aio.aclose()
            except Exception:
                pass
            try:
                client.close()
            except Exception:
                pass
        try: await ws.close()
        except RuntimeError: pass
