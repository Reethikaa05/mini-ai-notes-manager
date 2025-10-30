import React from 'react';

export default function NotesList({notes}){
  if(!notes || notes.length === 0) return <div className="card">No notes found</div>
  return (
    <div className="list">
      {notes.map(n=> (
        <div className="note" key={n.id}>
          <h4>{n.title} <small>{n.score? `(score: ${n.score.toFixed(3)})` : ''}</small></h4>
          <p>{n.content}</p>
        </div>
      ))}
    </div>
  )
}
