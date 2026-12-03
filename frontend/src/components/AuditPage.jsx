import {useEffect,useState} from 'react';
import {ShieldCheck,RefreshCw} from 'lucide-react';
import {api} from '../lib/api.js';
export default function AuditPage(){
 const [events,setEvents]=useState([]),[error,setError]=useState('');
 async function load(){setError('');try{const r=await api.audit();setEvents(r.events||[])}catch(e){setError(e.message)}}
 useEffect(()=>{load()},[]);
 return <div className="jr-module"><div className="jr-module-head"><div><p className="eyebrow">ACCOUNTABILITY / SERVER AUDIT</p><h2>Operational audit.</h2><p>Server-recorded actions, identity and referenced record. Latest 100 events.</p></div><button className="jr-outline" onClick={load}><RefreshCw size={16}/> Refresh</button></div>{error&&<p className="jr-error">{error}</p>}<div className="jr-panel"><div className="jr-data-table"><table><thead><tr><th>Timestamp UTC</th><th>Actor</th><th>Action</th><th>Target</th></tr></thead><tbody>{events.map(x=><tr key={x.id}><td>{x.created_at?.slice(0,19).replace('T',' ')}</td><td>{x.actor||'System'}</td><td>{x.action}</td><td>{x.target_type} {x.target_id?.slice(0,17)||''}</td></tr>)}</tbody></table></div></div></div>
}
