import {useEffect,useState} from 'react';
import {ArrowLeft,UsersRound,Plus} from 'lucide-react';
import {api} from '../lib/api.js';
export default function TeamPage({user,onBack,onLogout}){
 const [users,setUsers]=useState([]),[username,setUsername]=useState(''),[password,setPassword]=useState(''),[role,setRole]=useState('operator'),[busy,setBusy]=useState(false),[error,setError]=useState(''),[message,setMessage]=useState('');
 const canCreate=user.permissions?.includes('users:create'),canManage=user.permissions?.includes('users:manage');
 async function reload(){let r=await api.users();setUsers(r.users||[])}
 useEffect(()=>{reload().catch(e=>setError(e.message))},[]);
 async function add(e){e.preventDefault();setError('');setMessage('');setBusy(true);try{await api.createUser({username:username.trim().toLowerCase(),password,role});await reload();setUsername('');setPassword('');setMessage('Account created successfully.')}catch(e){setError(e.message)}finally{setBusy(false)}}
 async function flip(x){if(!window.confirm(`${x.active?'Deactivate':'Activate'} ${x.username}?`))return;setError('');setBusy(true);try{await api.setUserActive(x.id,!x.active);await reload();setMessage('User status updated')}catch(e){setError(e.message)}finally{setBusy(false)}}
 return <main className="jr-page"><header className="jr-page-header"><button className="jr-back" onClick={onBack}><ArrowLeft size={17}/> Back to workspace</button><button className="jr-outline" onClick={onLogout}>Sign out</button></header>
  <div className="jr-page-intro"><p className="jr-overline">ADMINISTRATION / ACCOUNTS</p><h1>Team & permissions.</h1><p className="jr-muted">Identity lifecycle and explicit role assignment.</p></div>
  {error&&<p className="jr-error" role="alert">{error}</p>}{message&&<p className="jr-success">{message}</p>}
  <div className="jr-two-column"><section className="jr-panel"><h2><UsersRound size={19}/> Registered users</h2><div className="jr-user-list">{users.map(x=><div className="jr-user-row" key={x.id}><div><strong>{x.username}</strong><p>{x.role.toUpperCase()}</p><span className={x.active?'jr-user-active':'jr-user-inactive'}>{x.active?'Active':'Inactive'}</span></div>{canManage&&x.id!==user.id&&<button className="jr-outline" type="button" disabled={busy} onClick={()=>flip(x)}>{x.active?'Deactivate':'Activate'}</button>}</div>)}</div></section>
  {canCreate&&<section className="jr-panel"><h2><Plus size={19}/> Create local account</h2><form className="jr-form" onSubmit={add}><label>Username</label><input required pattern="[a-z0-9_.-]{3,32}" minLength={3} maxLength={32} value={username} onChange={e=>setUsername(e.target.value)}/><label>Role</label><select value={role} onChange={e=>setRole(e.target.value)}>{['admin','supervisor','operator','technician'].map(x=><option key={x} value={x}>{x.toUpperCase()}</option>)}</select><label>Initial password</label><input type="password" autoComplete="new-password" required minLength={12} maxLength={128} value={password} onChange={e=>setPassword(e.target.value)}/><button className="jr-primary" disabled={busy}>Create account</button></form></section>}</div>
 </main>
}
