"""Native Gemini Live WebSocket relay. API key stays server-side.
Audio: 16 kHz signed PCM16 input, 24 kHz signed PCM16 output.
Session tool calls can propose ONLY; no LLM tool has approval or commit authority.
"""
import os
import asyncio
import json
import time
from fastapi import WebSocket, WebSocketDisconnect
from . import engine
from .reasoning import analyze
from .auth import require_role
from .gemini_config import create_client, select_route, GeminiConfigurationError

SYSTEM_PROMPT="""You are JalRakshak Resolve, a Hindi/Hinglish-first water operations VOICE assistant. This is a SIMULATED rural pumping scheme. Speak briefly and naturally, follow user language, be honest about unknowns, and remain interruptible. Use tools to identify pumps, create incidents, inspect referenced maintenance records and draft permitted actions. NEVER claim a spare part is reserved merely because it was drafted. The operator must confirm the asset label AND associated tank feed, and explicitly approve the transaction on the app screen. You have NO direct pump-control tool and must not instruct bypassing physical safety controls. When information changes, call correct_incident, disclose the invalidations, and ask for fresh approval. Source IDs must exist. If user asks for a diagnosis, present possible explanations with uncertainty. Distinguish offline simulation from live model tools. Never call commit/reserve/approve/compensate/confirm: they are forbidden to you. A spoken correction only creates a TENTATIVE correction, it does not change equipment identity or release stock. Ask the authenticated operator to open the correction confirmation in the UI. Investigate_incident performs a separate real Gemini reasoning call when credentials are working; when it says OFFLINE_RULE_PREVIEW never pretend that it is Gemini reasoning. Only draft a reservation using a current validated Gemini analysis_id. Keep replies short in Hindi/Hinglish and state uncertainty. On noisy or ambiguous entity names, ask for clarification."""

def tool_declarations():
    from google.genai import types
    return [types.Tool(function_declarations=[
        types.FunctionDeclaration(name='resolve_asset',description='Resolve spoken pump name against registered simulated assets; read-back is still required.',parameters={'type':'OBJECT','properties':{'text':{'type':'STRING'}},'required':['text']}),
        types.FunctionDeclaration(name='open_incident',description='Create an incident after equipment identity is resolved. No physical action.',parameters={'type':'OBJECT','properties':{'asset_id':{'type':'STRING'},'symptoms':{'type':'STRING'}},'required':['asset_id','symptoms']}),
        types.FunctionDeclaration(name='investigate_incident',description='Retrieve cited simulated maintenance records and explicit scenario impact data.',parameters={'type':'OBJECT','properties':{'incident_id':{'type':'STRING'}},'required':['incident_id']}),
        types.FunctionDeclaration(name='draft_reservation',description='Draft a spare proposal only AFTER investigate_incident returns a verified Gemini analysis_id. Not a reservation or approval.',parameters={'type':'OBJECT','properties':{'incident_id':{'type':'STRING'},'part_id':{'type':'STRING'},'qty':{'type':'INTEGER'},'analysis_id':{'type':'STRING'}},'required':['incident_id','part_id','qty','analysis_id']}),
        types.FunctionDeclaration(name='correct_incident',description='PROPOSE ONLY: create a tentative correction and block conflicting commits. Human must confirm it in the authenticated UI; do not claim the correction occurred.',parameters={'type':'OBJECT','properties':{'incident_id':{'type':'STRING'},'asset_id':{'type':'STRING'}},'required':['incident_id','asset_id']}),
    ])]

ALLOWED_TOOLS=frozenset({'resolve_asset','open_incident','investigate_incident','draft_reservation','correct_incident'})

def execute_tool(name,args,principal):
    require_role(principal,2)
    if name not in ALLOWED_TOOLS:return {'error':'Tool not allowlisted'}
    try:
        if name=='resolve_asset': return engine.resolve_asset(args.get('text',''))
        if name=='open_incident':return {'incident_id':engine.new_incident(args['asset_id'],args['symptoms']),'simulated':True}
        if name=='investigate_incident':
            result=analyze(args['incident_id'],use_ai=True)
            return {k:v for k,v in result.items() if k in ('summary','question','hypotheses','citations','sources','plan','mode','analysis_id','incident_version','recommended_step','stale','reasoning_ms','reasoning_error')}
        if name=='draft_reservation':
            aid=args.get('analysis_id')
            if not aid:return {'error':'Run a current grounded investigation first; analysis_id required'}
            with engine.open_db(engine.APPDB) as db:
                row=db.execute('SELECT mode FROM reasoning_snapshot WHERE id=?',(aid,)).fetchone()
            if not row or row['mode']!='GEMINI_TEXT_REASONING':return {'error':'Only a validated current Gemini reasoning result can generate a voice-derived reservation proposal.'}
            oid=engine.propose(args['incident_id'],'RESERVE',args['part_id'],int(args.get('qty',1)),analysis_id=aid,principal=principal,origin='gemini')
            return {'operation_id':oid,'state':'PROPOSED','must_use_human_approval':True,'committed':False}
        if name=='correct_incident':return engine.begin_correction(args['incident_id'],args['asset_id'],principal,reason='Tentative correction interpreted from Live session; operator must confirm in UI')
        return {'error':'Tool not permitted'}
    except Exception as exc:return {'error':str(exc)[:300]}

async def websocket_live(ws:WebSocket,principal):
    require_role(principal,2)
    await ws.accept()
    if not select_route().configured:
        await ws.send_json({'type':'error','message':'No Gemini credentials configured. Local text simulation still works. See .env.example.'})
        await ws.close(code=1008)
        return
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        await ws.send_json({'type':'error','message':'Install google-genai from requirements.txt'})
        await ws.close(code=1011);return
    route=select_route()
    client=create_client(route)
    config=types.LiveConnectConfig(response_modalities=[types.Modality.AUDIO],
         system_instruction=types.Content(parts=[types.Part(text=SYSTEM_PROMPT)]),
         input_audio_transcription=types.AudioTranscriptionConfig(),
         output_audio_transcription=types.AudioTranscriptionConfig(),
         tools=tool_declarations())
    model=os.getenv('GEMINI_LIVE_MODEL','gemini-3.8-live')
    started=time.monotonic();last_sent=None;turn_end_at=None;first_audio=False;last_input_text=''
    send_lock=asyncio.Lock()
    try:
        async with client.aio.live.connect(model=model,config=config) as live:
            await ws.send_json({'type':'ready','model':model,'mode':'native-gemini-live','simulated_operational_data':True,'authenticated_role':principal.role,'route':route.provider,'api_version':route.api_version,'sdk_version':__import__('importlib.metadata',fromlist=['version']).version('google-genai')})
            async def from_browser():
                nonlocal last_sent,turn_end_at,first_audio
                while True:
                    message=await ws.receive()
                    if message['type']=='websocket.disconnect':return
                    if message.get('bytes') is not None:
                        last_sent=time.monotonic();turn_end_at=None;first_audio=False
                        async with send_lock:
                            await live.send_realtime_input(audio=types.Blob(data=message['bytes'],mime_type='audio/pcm;rate=16000'))
                    elif message.get('text'):
                        m=json.loads(message['text'])
                        if m.get('type')=='text':
                            last_sent=time.monotonic();turn_end_at=None;first_audio=False
                            async with send_lock:await live.send_realtime_input(text=m['text'])
                        elif m.get('type')=='audio_stream_end':
                            turn_end_at=time.monotonic()
                            async with send_lock:await live.send_realtime_input(audio_stream_end=True)
                        elif m.get('type')=='stop':return
            async def from_gemini():
                nonlocal first_audio,last_input_text
                while True:
                    # The SDK receive iterator can finish after a TURN; keep the session alive.
                    async for resp in live.receive():
                        content=resp.server_content
                        if content:
                            if content.interrupted:
                                await asyncio.to_thread(engine.interrupt_correction_session,principal)
                                await ws.send_json({'type':'interrupted','note':'Gemini interruption invalidated pending read-back acknowledgements; in-flight external requests are not cancelled.'})
                            if content.input_transcription and content.input_transcription.text:
                                last_input_text=content.input_transcription.text
                                await ws.send_json({'type':'transcript','speaker':'operator','text':last_input_text})
                            if content.output_transcription and content.output_transcription.text:
                                await ws.send_json({'type':'transcript','speaker':'gemini','text':content.output_transcription.text})
                            if content.model_turn:
                                for part in content.model_turn.parts:
                                    if part.inline_data and part.inline_data.data:
                                        if not first_audio:
                                            if turn_end_at is not None:
                                                latency=(time.monotonic()-turn_end_at)*1000
                                                engine.record_metric('first_audio_ms',latency,{'model':model,'measurement':'after browser audio-stream-end or text input'})
                                                await ws.send_json({'type':'latency','first_audio_ms':round(latency)})
                                            else:
                                                await ws.send_json({'type':'latency','first_audio_ms':None,'note':'Streaming response before explicit utterance-end; cannot measure end-to-first-audio reliably'})
                                            first_audio=True
                                        await ws.send_bytes(part.inline_data.data)
                            if content.turn_complete:await ws.send_json({'type':'turn_complete'})
                        if resp.tool_call:
                            answers=[]
                            for fc in resp.tool_call.function_calls:
                                args=dict(fc.args or {})
                                # Two correlated outputs from the same model are NOT independent.
                                # A transcript/tool-call mismatch is useful to catch; registry and
                                # distinguishing human read-back remain the primary safeguards.
                                observed=engine.resolve_asset(last_input_text) if last_input_text else {'matched':False}
                                if fc.name in ('open_incident','correct_incident') and observed.get('matched') and args.get('asset_id')!=observed['asset']['id']:
                                    result={'error':'Transcript and requested asset disagree. Ask operator to clarify asset and distinguishing tank feed before any proposal.'}
                                else:
                                    await ws.send_json({'type':'tool_running','name':fc.name,'message':'Checking records safely; consequential actions require human authorization'})
                                    started_tool=time.monotonic()
                                    result=await asyncio.to_thread(execute_tool,fc.name,args,principal)
                                    engine.record_metric('tool_ms',(time.monotonic()-started_tool)*1000,{'tool':fc.name,'model':model})
                                await ws.send_json({'type':'tool','name':fc.name,'args':args,'result':result})
                                answers.append(types.FunctionResponse(name=fc.name,id=fc.id,response={'result':result}))
                            if answers:
                                async with send_lock:await live.send_tool_response(function_responses=answers)
                    await asyncio.sleep(0)
            sender=asyncio.create_task(from_browser());receiver=asyncio.create_task(from_gemini())
            done,pending=await asyncio.wait((sender,receiver),return_when=asyncio.FIRST_COMPLETED)
            for task in pending:task.cancel()
            await asyncio.gather(*pending,return_exceptions=True)
            for task in done:
                exc=task.exception()
                if exc:raise exc
    except (WebSocketDisconnect,RuntimeError):pass
    except Exception as exc:
        try:await ws.send_json({'type':'error','message':f'Gemini Live session failed: {str(exc)[:300]}'})
        except Exception:pass
    finally:
        # On dropped WebSocket/failed model handshake, earlier correction read-back
        # acknowledgements cannot remain valid in the same demo session.
        try:
            await asyncio.to_thread(engine.interrupt_correction_session, principal)
        except Exception:
            pass
        try:await ws.close()
        except Exception:pass
