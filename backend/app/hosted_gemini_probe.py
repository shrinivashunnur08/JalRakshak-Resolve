"""One-shot, read-only diagnostic for JalRakshak's hosted Developer API.
Run explicitly as python -m app.hosted_gemini_probe. No operational records are read or changed.
Only fixed fictional test text is sent. Never prints credentials or raw provider messages.
"""
import asyncio
import hashlib
import json
import os
import platform
import re
import sys
from importlib.metadata import version


def log(message):
    print('JR_PROBE ' + message, flush=True)


def classify(message):
    value = str(message or '').lower()
    for words, label in [
        (('user location', 'unsupported location', 'not supported in your country', 'not available in your region'), 'LOCATION_RESTRICTED'),
        (('api key not valid', 'api_key_invalid', 'invalid api key', 'api key expired'), 'INVALID_KEY'),
        (('api key service blocked', 'api_key_service_blocked', 'api_key_ip_address_blocked', 'ip address blocked'), 'KEY_RESTRICTION'),
        (('billing', 'paid tier'), 'BILLING_OR_TIER'),
        (('quota', 'resource_exhausted', 'rate limit'), 'QUOTA'),
        (('permission_denied', 'permission denied', 'access denied'), 'PERMISSION'),
        (('not found', 'not_found', 'not supported for'), 'MODEL_OR_ENDPOINT'),
        (('invalid argument', 'invalid_argument', 'invalid payload'), 'INVALID_ARGUMENT'),
        (('high demand', 'unavailable', 'overloaded'), 'CAPACITY'),
    ]:
        if any(w in value for w in words):
            return label
    return 'UNCLASSIFIED' if value else 'NO_REASON'


def error_fields(exc):
    response = getattr(exc, 'response', None)
    status = getattr(response, 'status_code', None)
    received = getattr(exc, 'rcvd', None)
    close = getattr(received, 'code', None)
    code = getattr(exc, 'code', None)
    reason = getattr(received, 'reason', None) or getattr(exc, 'message', None)
    # The SDK can wrap a WebSocket exception. Walk the cause/context safely.
    seen = {id(exc)}
    inner = exc.__cause__ or exc.__context__
    while inner is not None and id(inner) not in seen:
        seen.add(id(inner))
        frame = getattr(inner, 'rcvd', None)
        close = close or getattr(frame, 'code', None)
        reason = reason or getattr(frame, 'reason', None) or getattr(inner, 'message', None)
        inner = inner.__cause__ or inner.__context__
    safe = lambda x: str(x) if isinstance(x, int) else '-'
    return f'type={type(exc).__name__} http={safe(status)} ws={safe(close)} api={safe(code)} category={classify(reason or str(exc))}'


async def text_probe(voice):
    client = None
    try:
        async with asyncio.timeout(12):
            client = voice.genai_client()
            model = os.getenv('GEMINI_MODEL', 'gemini-3.1-flash-lite').strip()
            result = await client.aio.models.generate_content(model=model, contents='Reply with exactly JR_PROBE_OK.')
            if result.text and result.text.strip():
                log('TEXT PASS (actual response returned)')
            else:
                log('TEXT FAIL empty response')
    except Exception as exc:
        log('TEXT FAIL ' + error_fields(exc))
    finally:
        await close_client(client)


async def close_client(client):
    if client is not None:
        try:
            await asyncio.wait_for(client.aio.aclose(), timeout=2)
        except Exception:
            pass
        try:
            client.close()
        except Exception:
            pass


async def live_probe(voice, full):
    label = 'LIVE_FULL' if full else 'LIVE_MINIMAL'
    client = None
    try:
        async with asyncio.timeout(12):
            client = voice.genai_client(live=True)
            config = voice.live_session_config() if full else {'response_modalities': ['AUDIO']}
            async with client.aio.live.connect(model=voice.configured_live_model(), config=config):
                log(label + ' PASS setup accepted')
        return True
    except Exception as exc:
        log(label + ' FAIL ' + error_fields(exc))
        return False
    finally:
        await close_client(client)


async def raw_probe(voice):
    # A direct minimal protocol check, bypassing SDK serialization.
    # No operational data, no audio, no model output requested.
    from urllib.parse import urlencode
    from websockets.asyncio.client import connect
    model = voice.configured_live_model()
    if not model.startswith('models/'):
        model = 'models/' + model
    url = ('wss://generativelanguage.googleapis.com/ws/'
           'google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?'
           + urlencode({'key': voice.developer_key()}))
    try:
        async with asyncio.timeout(12):
            async with connect(url, open_timeout=8, close_timeout=2) as ws:
                await ws.send(json.dumps({'setup': {'model': model, 'generationConfig': {'responseModalities': ['AUDIO']}}}))
                response = json.loads(await ws.recv())
                if 'setupComplete' in response:
                    log('LIVE_RAW PASS setup accepted')
                else:
                    log('LIVE_RAW FAIL unexpected setup response')
    except Exception as exc:
        log('LIVE_RAW FAIL ' + error_fields(exc))


async def main():
    from . import voice
    if voice.gemini_provider() != 'developer' or not voice.developer_key():
        log('STOP expected Developer API and a configured key')
        return
    # Fingerprint is a short one-way hash, for private comparison only.
    key_id = hashlib.sha256(voice.developer_key().encode()).hexdigest()[:12]
    log(f'RUNTIME python={platform.python_version()} sdk={version("google-genai")} websockets={version("websockets")} key_id={key_id} commit={os.getenv("RENDER_GIT_COMMIT", "local")[:12]}')
    await text_probe(voice)
    minimal = await live_probe(voice, False)
    full = await live_probe(voice, True)
    if not minimal or not full:
        await raw_probe(voice)
    log('END (setup probes do not verify microphone or audio)')


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as exc:
        log('STOP ' + error_fields(exc))
