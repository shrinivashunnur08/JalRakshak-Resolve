import {useState} from 'react';
import {Waves,LockKeyhole,ArrowRight,Eye,EyeOff,ShieldCheck} from 'lucide-react';
export default function LoginPage({onLogin}){
 const [username,setUsername]=useState(''),[password,setPassword]=useState(''),[show,setShow]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState('');
 async function submit(e){e.preventDefault();setError('');setBusy(true);try{await onLogin(username.trim().toLowerCase(),password)}catch(e){setError(e.message)}finally{setBusy(false)}}
 return <div className="jr-auth-layout"><section className="jr-auth-story">
  <div className="jr-auth-brand"><Waves size={26}/><strong>JALRAKSHAK / RESOLVE</strong></div>
  <div className="jr-auth-story-content"><p className="jr-overline">FIELD DOSSIER · OPERATIONS</p><h1>The field changes.<br/><em>The record stays accountable.</em></h1>
  <p>Evidence-led maintenance coordination with human authorization and verifiable recovery.</p>
  <div className="jr-auth-principles"><span>01 / Understand</span><span>02 / Coordinate</span><span>03 / Recover</span></div></div>
  <p className="jr-auth-footnote">SIMULATED LOCAL FIELD ENVIRONMENT</p></section>
  <section className="jr-auth-form-side"><form className="jr-auth-form" onSubmit={submit}>
   <div className="jr-form-icon"><LockKeyhole size={24}/></div><p className="jr-overline">AUTHORIZED ACCESS</p><h2>Welcome back.</h2><p className="jr-muted">Sign in to your operations workspace.</p>
   <label htmlFor="jr-username">Username</label><input id="jr-username" autoComplete="username" placeholder="Username" value={username} onChange={e=>setUsername(e.target.value)} required maxLength={32}/>
   <label htmlFor="jr-password">Password</label><div className="jr-password"><input id="jr-password" autoComplete="current-password" type={show?'text':'password'} value={password} onChange={e=>setPassword(e.target.value)} required/><button type="button" aria-label="Toggle password visibility" onClick={()=>setShow(!show)}>{show?<EyeOff size={18}/>:<Eye size={18}/>}</button></div>
   {error&&<p className="jr-error" role="alert">{error}</p>}
   <button className="jr-primary" disabled={busy}>{busy?'Authenticating…':'Enter workspace'}<ArrowRight size={17}/></button>
   <p className="jr-auth-assurance"><ShieldCheck size={17}/>Backend-enforced permissions · 8-hour local sessions</p>
  </form></section></div>
}
