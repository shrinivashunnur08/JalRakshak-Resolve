import {useEffect,useState} from 'react';
import App from './App.jsx';
import LoginPage from './components/LoginPage.jsx';
import AccountPage from './components/AccountPage.jsx';
import TeamPage from './components/TeamPage.jsx';
import {api,setCsrfToken} from './lib/api.js';
export default function Root(){
 const [session,setSession]=useState(null),[loading,setLoading]=useState(true),[page,setPage]=useState('desk'),[error,setError]=useState('');
 useEffect(()=>{
  let active=true;
  api.session().then(s=>{if(!active)return;if(s.authenticated){setCsrfToken(s.csrf_token);setSession(s)}else{setCsrfToken(null);setSession(null)}})
    .catch(()=>{if(active){setCsrfToken(null);setSession(null)}}).finally(()=>{if(active)setLoading(false)});
  const expire=()=>{setCsrfToken(null);setSession(null);setPage('desk')};
  window.addEventListener('jr-session-expired',expire);
  return()=>{active=false;window.removeEventListener('jr-session-expired',expire)};
 },[]);
 async function login(username,password){const s=await api.login(username,password);if(!s.authenticated)throw Error('Login not confirmed');setCsrfToken(s.csrf_token);setSession(s);setPage('desk');setError('')}
 async function logout(){try{await api.logout();setCsrfToken(null);setSession(null);setPage('desk');setError('')}catch(e){setError(e.message)}}
 function navigate(page){if(page==='team'&&!session?.user?.permissions?.includes('users:read')){setError('Insufficient permissions');return;}setPage(page);setError('')}
 if(loading)return <div className="jr-loading"><div className="jr-loading-mark">JR</div><p>Checking secure session…</p></div>;
 if(!session)return <LoginPage onLogin={login}/>;
 return <>{error&&<p className="jr-global-error" role="alert">{error}</p>}
   {page==='desk'&&<App session={session} onLogout={logout} onNavigate={navigate}/>}
   {page==='account'&&<AccountPage user={session.user} onBack={()=>navigate('desk')} onLogout={logout}/>}
   {page==='team'&&session.user.permissions?.includes('users:read')&&<TeamPage user={session.user} onBack={()=>navigate('desk')} onLogout={logout}/>}
 </>;
}
