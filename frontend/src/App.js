import React, { useState, useEffect } from 'react';
import AddNote from './components/AddNote';
import NotesList from './components/NotesList';
import SearchBar from './components/SearchBar';

const API = 'http://127.0.0.1:8000';

export default function App(){
  const [notes, setNotes] = useState([]);
  const [results, setResults] = useState([]);
  const [token, setToken] = useState(localStorage.getItem('token') || '');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');

  const fetchNotes = async ()=>{
    if(!token) return;
    const res = await fetch(`${API}/notes`, {headers: {Authorization: `Bearer ${token}`}});
    const data = await res.json();
    setNotes(data);
  }

  useEffect(()=>{ fetchNotes(); }, [token]);

  const login = async (e)=>{
    e.preventDefault();
    const form = new URLSearchParams();
    form.append('username', username);
    form.append('password', password);
    const res = await fetch(`${API}/auth/token`, {method: 'POST', body: form});
    const data = await res.json();
    if(data.access_token){
      setToken(data.access_token);
      localStorage.setItem('token', data.access_token);
    } else {
      alert('login failed');
    }
  }

  const logout = ()=>{ setToken(''); localStorage.removeItem('token'); }

  return (
    <div className="container">
      <h1>Mini AI Notes Manager</h1>
      {!token ? (
        <form className="card" onSubmit={login}>
          <h3>Sign in / Register (use Register endpoint if needed)</h3>
          <input placeholder="username" value={username} onChange={e=>setUsername(e.target.value)} />
          <input placeholder="password" type="password" value={password} onChange={e=>setPassword(e.target.value)} />
          <button type="submit">Sign in</button>
        </form>
      ) : (
        <div className="card">
          <div>Signed in</div>
          <button onClick={logout}>Logout</button>
        </div>
      )}

      <AddNote onAdded={fetchNotes} api={API} token={token} />
      <SearchBar api={API} setResults={setResults} token={token} />
      <NotesList notes={results.length? results : notes} />
    </div>
  )
}
