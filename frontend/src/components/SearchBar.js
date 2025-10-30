import React, { useState } from 'react';

export default function SearchBar({api, setResults, token}){
  const [q, setQ] = useState('');
  const [loading, setLoading] = useState(false);

  const search = async (e)=>{
    e.preventDefault();
    if(!q) return;
    setLoading(true);
    const res = await fetch(`${api}/search`, {
      method: 'POST',
      headers: {'Content-Type':'application/json', Authorization: token? `Bearer ${token}` : ''},
      body: JSON.stringify({query:q, top_k:5})
    });
    const data = await res.json();
    setResults(data.results || []);
    setLoading(false);
  }

  return (
    <form className="card" onSubmit={search}>
      <h3>Search Notes</h3>
      <input value={q} onChange={e=>setQ(e.target.value)} placeholder="Search query" />
      <button type="submit">{loading? 'Searching...' : 'Search'}</button>
    </form>
  )
}
