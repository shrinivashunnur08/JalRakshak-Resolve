"""Chunk 01: config, offline invariants, safe version selection."""
import pytest
from server.gemini_config import select_route, GeminiConfigurationError


def test_default_offline():
    r=select_route({})
    assert r.provider=='offline'
    assert not r.configured


def test_developer_route_explicit_beta():
    r=select_route({'GEMINI_API_KEY':'local-not-real','GEMINI_PROVIDER':'developer'})
    assert r.provider=='developer' and r.api_version=='v1beta'
    assert r.model_live=='gemini-3.8-live'


def test_enterprise_takes_precedence_in_auto():
    r=select_route({'GOOGLE_GENAI_USE_ENTERPRISE':'true','GOOGLE_CLOUD_PROJECT':'test-project','GEMINI_API_KEY':'other'})
    assert r.provider=='enterprise' and r.project=='test-project' and r.api_version=='v1'


def test_enterprise_needs_project():
    with pytest.raises(GeminiConfigurationError):
        select_route({'GEMINI_PROVIDER':'enterprise'})


def test_developer_needs_key():
    with pytest.raises(GeminiConfigurationError):
        select_route({'GEMINI_PROVIDER':'developer'})


def test_invalid_provider_refused():
    with pytest.raises(GeminiConfigurationError):
        select_route({'GEMINI_PROVIDER':'unspecified-special'})


def test_vertex_legacy_works_only_if_explicit_and_has_project():
    r=select_route({'GOOGLE_GENAI_USE_VERTEXAI':'true','GOOGLE_CLOUD_PROJECT':'demo'})
    assert r.provider=='vertex_legacy' and r.api_version=='v1'


def test_reasoning_model_remains_configurable():
    r=select_route({'GEMINI_API_KEY':'fake','GEMINI_REASONING_MODEL':'custom-test-model'})
    assert r.model_reasoning=='custom-test-model'


def test_disconnect_cleanup_invalidates_acknowledgement(monkeypatch):
    """A failed Live handshake cannot preserve an earlier acknowledged read-back."""
    import asyncio
    import sys
    import types as pytypes
    from server import live

    # Exercise this without a live API key or the optional SDK installed.
    gt=pytypes.ModuleType('google.genai.types')
    gt.Modality=pytypes.SimpleNamespace(AUDIO='AUDIO')
    gt.LiveConnectConfig=lambda **kw:kw
    gt.Content=lambda **kw:kw
    gt.Part=lambda **kw:kw
    gt.AudioTranscriptionConfig=lambda **kw:kw
    gt.Tool=lambda **kw:kw
    gt.FunctionDeclaration=lambda **kw:kw
    g=pytypes.ModuleType('google')
    genai=pytypes.ModuleType('google.genai')
    genai.types=gt
    g.genai=genai
    monkeypatch.setitem(sys.modules,'google',g)
    monkeypatch.setitem(sys.modules,'google.genai',genai)
    monkeypatch.setitem(sys.modules,'google.genai.types',gt)
    monkeypatch.setattr(live,'require_role',lambda p,t:None)
    monkeypatch.setattr(live,'select_route',lambda:pytypes.SimpleNamespace(configured=True,provider='developer',api_version='v1beta'))
    events=[]
    monkeypatch.setattr(live.engine,'interrupt_correction_session',lambda p: events.append('invalidated'))

    class FailingConnect:
        async def __aenter__(self):raise OSError('Simulated handshake rejection')
        async def __aexit__(self,*args):return False
    client=pytypes.SimpleNamespace(aio=pytypes.SimpleNamespace(live=pytypes.SimpleNamespace(connect=lambda **kw:FailingConnect())))
    monkeypatch.setattr(live,'create_client',lambda r:client)

    class WS:
        async def accept(self): events.append('accepted')
        async def send_json(self, data):events.append(data['type'])
        async def close(self, code=None):events.append('closed')
    asyncio.run(live.websocket_live(WS(),pytypes.SimpleNamespace(role='operator',session_id='test-session')))
    assert 'invalidated' in events
    assert 'error' in events

