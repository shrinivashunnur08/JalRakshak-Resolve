/* Single API client: cookies held by browser; CSRF stays in memory. */
let csrfToken = null;
export function setCsrfToken(value) { csrfToken = value || null; }

async function request(path, options={}) {
  const method=(options.method || 'GET').toUpperCase();
  const headers={...(options.body !== undefined ? {'Content-Type':'application/json'} : {}), ...options.headers};
  if(csrfToken && !['GET','HEAD','OPTIONS'].includes(method)) headers['X-CSRF-Token']=csrfToken;
  const res=await fetch('/api'+path, {credentials:'same-origin',...options,method,headers});
  const data=await res.json().catch(()=>({}));
  if(!res.ok) {
    if(res.status===401) { setCsrfToken(null); window.dispatchEvent(new Event('jr-session-expired')); }
    throw new Error(typeof data.detail === 'string' ? data.detail : 'HTTP '+res.status);
  }
  return data;
}
export const api={
  session:()=>request('/session'),
  login:(username,password)=>request('/login',{method:'POST',body:JSON.stringify({username,password})}),
  logout:()=>request('/logout',{method:'POST'}),
  changePassword:(currentPassword,newPassword)=>request('/change-password',{method:'POST',body:JSON.stringify({current_password:currentPassword,new_password:newPassword})}),
  bootstrap:()=>request('/bootstrap'),
  getIncident:id=>request('/incidents/'+encodeURIComponent(id)),
  createIncident:body=>request('/incidents',{method:'POST',body:JSON.stringify(body)}),
  config:()=>request('/config'),
  interpretText:text=>request('/intake/interpret',{method:'POST',body:JSON.stringify({text})}),
  maintenance:()=>request('/maintenance'),
  newMaintenancePlan:body=>request('/maintenance/plans',{method:'POST',body:JSON.stringify(body)}),
  issueVisit:id=>request('/maintenance/plans/'+encodeURIComponent(id)+'/issue',{method:'POST'}),
  submitVisit:(id,body)=>request('/maintenance/visits/'+encodeURIComponent(id)+'/submit',{method:'POST',body:JSON.stringify(body)}),
  verifyVisit:id=>request('/maintenance/visits/'+encodeURIComponent(id)+'/verify',{method:'POST'}),
  inventory:()=>request('/inventory'),
  propose:(id,note)=>request('/incidents/'+encodeURIComponent(id)+'/proposals',{method:'POST',body:JSON.stringify({note})}),
  approve:(id,proposal_id,expected_version,idempotency_key)=>request('/incidents/'+encodeURIComponent(id)+'/approve',{method:'POST',body:JSON.stringify({proposal_id,expected_version,idempotency_key})}),
  correct:(id,new_asset_id,expected_version)=>request('/incidents/'+encodeURIComponent(id)+'/correct',{method:'POST',body:JSON.stringify({new_asset_id,expected_version})}),
  createOrder:(id,assigned_to)=>request('/incidents/'+encodeURIComponent(id)+'/work-orders',{method:'POST',body:JSON.stringify({assigned_to:assigned_to||null})}),
  orders:()=>request('/work-orders'),
  submitOrder:(id,evidence_note)=>request('/work-orders/'+encodeURIComponent(id)+'/submit',{method:'POST',body:JSON.stringify({evidence_note})}),
  verifyOrder:id=>request('/work-orders/'+encodeURIComponent(id)+'/verify',{method:'POST'}),
  triage:id=>request('/incidents/'+encodeURIComponent(id)+'/triage'),
  evidence:id=>request('/incidents/'+encodeURIComponent(id)+'/evidence'),
  geminiCritique:(id,consent_to_send)=>request('/incidents/'+encodeURIComponent(id)+'/gemini-critique',{method:'POST',body:JSON.stringify({consent_to_send})}),
  knowledge:(q,model)=>request('/knowledge?'+new URLSearchParams({q, ...(model?{model}:{})})),
  agentReview:id=>request('/incidents/'+encodeURIComponent(id)+'/agent-review'),
  geminiSpecialists:(id,consent_to_send)=>request('/incidents/'+encodeURIComponent(id)+'/gemini-specialists',{method:'POST',body:JSON.stringify({consent_to_send})}),
  injectUnknown:id=>request('/dev/incidents/'+encodeURIComponent(id)+'/inject-unknown',{method:'POST'}),
  reconcileUnknown:(id,operation_id)=>request('/dev/incidents/'+encodeURIComponent(id)+'/reconcile/'+encodeURIComponent(operation_id),{method:'POST'}),
  async uploadManual(file,model){
    const form=new FormData();form.append('model',model);form.append('document',file);
    const response=await fetch('/api/knowledge/upload',{method:'POST',credentials:'same-origin',headers:{'X-CSRF-Token':csrfToken||''},body:form});
    const result=await response.json().catch(()=>({}));
    if(!response.ok)throw new Error(typeof result.detail==='string'?result.detail:'Upload failed');
    return result;
  },
  sensorReadings:body=>request('/sensors/readings',{method:'POST',body:JSON.stringify(body)}),
  sensorInsights:id=>request('/sensors/'+encodeURIComponent(id)+'/insights'),
  audit:()=>request('/audit'),
  users:()=>request('/users'),
  createUser:body=>request('/users',{method:'POST',body:JSON.stringify(body)}),
  setUserActive:(id,active)=>request('/users/'+encodeURIComponent(id),{method:'PATCH',body:JSON.stringify({active})}),
};
export function csrfForVoice(){return csrfToken;}
