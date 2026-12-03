import {useEffect,useState} from 'react';
import {CalendarClock,ClipboardCheck,ShieldCheck} from 'lucide-react';
import {api} from '../lib/api.js';

const DEFAULT_STEPS = 'Check vibration reading\nInspect bearings and mounting\nRecord electrical trip codes';

export default function MaintenancePage({assets,user}){
  const [data,setData]=useState(null),[error,setError]=useState(''),[message,setMessage]=useState(''),[busy,setBusy]=useState(false);
  const [assetId,setAssetId]=useState('P-02'),[cadence,setCadence]=useState(30),[due,setDue]=useState(''),[worker,setWorker]=useState(''),[steps,setSteps]=useState(DEFAULT_STEPS);
  const [notes,setNotes]=useState({});
  const canPlan=user.permissions.includes('maintenance:plan');
  const canSubmit=user.permissions.includes('maintenance:submit');
  const canVerify=user.permissions.includes('maintenance:verify');

  async function reload(){setData(await api.maintenance());}
  useEffect(()=>{let alive=true;api.maintenance().then(r=>{if(alive){setData(r);setDue(r.today)}}).catch(e=>{if(alive)setError(e.message)});return()=>{alive=false}},[]);
  async function action(job){setBusy(true);setError('');setMessage('');try{await job();await reload();setMessage('Action recorded in local audit log. No external dispatch was issued.')}catch(e){setError(e.message)}finally{setBusy(false)}}
  function getNote(id,key){return notes[id]?.[key]||''}
  function setNote(id,key,value){setNotes(old=>({...old,[id]:{...(old[id]||{}),[key]:value}}))}

  return <div className="jr-module">
    <div className="jr-module-head"><div><p className="eyebrow">MAINTENANCE / PREVENTIVE</p><h2>Scheduled inspections.</h2><p>Assign periodic field checks, record handovers and require independent verification. Local demo only; no vendor dispatch.</p></div><CalendarClock size={30}/></div>
    {error&&<p className="jr-error" role="alert">{error}</p>}
    {message&&<p className="jr-success" role="status">{message}</p>}
    {!data?<div className="jr-panel">Loading maintenance records…</div>:<>
      {canPlan&&<section className="jr-panel"><h3>Create maintenance schedule</h3><p className="jr-muted">Use an actual due date for a fictional equipment inspection. The backend will prevent premature issuing.</p>
        <form className="jr-form" onSubmit={e=>{e.preventDefault();action(()=>api.newMaintenancePlan({asset_id:assetId,cadence_days:Number(cadence),next_due:due,checklist:steps.split('\n').map(x=>x.trim()).filter(Boolean),assigned_to:worker||null}))}}>
          <div className="jr-section-grid"><label>Equipment<select value={assetId} onChange={e=>setAssetId(e.target.value)}>{assets.map(x=><option key={x.id} value={x.id}>{x.id} · {x.site}</option>)}</select></label><label>Repeat every (days)<input type="number" min="1" max="365" value={cadence} onChange={e=>setCadence(e.target.value)}/></label>
          <label>First due date<input type="date" value={due} onChange={e=>setDue(e.target.value)}/></label><label>Assigned field worker<select value={worker} onChange={e=>setWorker(e.target.value)}><option value="">Unassigned</option>{data.eligible_workers.map(x=><option key={x.id} value={x.id}>{x.username} · {x.role}</option>)}</select></label></div>
          <label>Checklist — one check per line<textarea rows={4} value={steps} onChange={e=>setSteps(e.target.value)}/></label>
          <div><button type="submit" className="jr-primary" disabled={busy||!due}>Create schedule</button></div>
        </form>
      </section>}
      <section className="jr-panel"><h3>Active schedules</h3>{data.plans.length===0?<p className="jr-muted">No preventive schedules yet.</p>:data.plans.map(x=><div className="jr-trace-row" key={x.id}><strong>{x.asset_id} · every {x.cadence_days} days</strong><p>Next due: {x.next_due} · {x.assignee_username||'Unassigned'}</p><p className="jr-muted">{x.checklist.join(' / ')}</p><span className="jr-tag">{x.due_now?'DUE FOR ISSUE':'SCHEDULED'}</span>{canPlan&&x.due_now&&<button type="button" className="jr-primary" disabled={busy} onClick={()=>action(()=>api.issueVisit(x.id))}>Issue local inspection visit</button>}</div>)}</section>
      <section className="jr-panel"><div className="jr-panel-title"><ClipboardCheck size={22}/><h3>Inspection visits & verification</h3></div>{data.visits.length===0?<p className="jr-muted">A due schedule must first be issued by a supervisor.</p>:data.visits.map(x=><div className="jr-trace-row" key={x.id}><strong>{x.asset_id} · {x.status}</strong><p>Due {x.due_date} · assigned to {x.assignee_username||'Available field worker'}</p>
        {x.evidence_note&&<p><strong>Evidence:</strong> {x.evidence_note}</p>}{x.handover_note&&<p><strong>Handover:</strong> {x.handover_note}</p>}
        {x.status==='ISSUED'&&canSubmit&&(!x.assigned_to||x.assigned_to===user.id)&&<div className="jr-form"><label>Inspection evidence<textarea rows={3} maxLength={1500} value={getNote(x.id,'evidence_note')} onChange={e=>setNote(x.id,'evidence_note',e.target.value)} placeholder="Detailed fictional field inspection evidence (minimum 20 characters)"/></label><label>Handover note<textarea rows={2} maxLength={600} value={getNote(x.id,'handover_note')} onChange={e=>setNote(x.id,'handover_note',e.target.value)}/></label><button className="jr-primary" type="button" disabled={busy||getNote(x.id,'evidence_note').trim().length<20} onClick={()=>action(()=>api.submitVisit(x.id,{evidence_note:getNote(x.id,'evidence_note'),handover_note:getNote(x.id,'handover_note')}))}>Submit evidence</button></div>}
        {x.status==='SUBMITTED'&&canVerify&&<button className="jr-primary" type="button" disabled={busy} onClick={()=>action(()=>api.verifyVisit(x.id))}><ShieldCheck size={15}/> Independently verify</button>}
      </div>)}</section>
      <p className="jr-muted">All assets and visits here are simulated. Closing a real maintenance job requires field evidence, an approved safety procedure and integration-specific checks that are not included in this local workflow.</p>
    </>}
  </div>;
}
