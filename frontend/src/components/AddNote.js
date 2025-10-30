import React, { useState } from 'react';

export default function AddNote({ onAdded, api, token }) {
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [tags, setTags] = useState('');
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    if (!title || !content) return alert('Title & Content required');
    setLoading(true);
    await fetch(`${api}/notes`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: token ? `Bearer ${token}` : '',
      },
      body: JSON.stringify({
        title,
        content,
        tags: tags.split(',').map((t) => t.trim()).filter(Boolean),
      }),
    });
    setTitle('');
    setContent('');
    setTags('');
    setLoading(false);
    onAdded();
  };

  return (
    <form
      onSubmit={submit}
      className="max-w-lg mx-auto mt-8 bg-white shadow-xl rounded-2xl p-6 flex flex-col gap-4 border border-gray-100"
    >
      <h3 className="text-2xl font-semibold text-gray-800 text-center mb-2">
        ✨ Add a New Note
      </h3>

      <input
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="Enter note title"
        className="p-3 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-blue-400 transition-all"
      />

      <textarea
        value={content}
        onChange={(e) => setContent(e.target.value)}
        placeholder="Write your content..."
        rows="5"
        className="p-3 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-blue-400 transition-all resize-none"
      />

      <input
        value={tags}
        onChange={(e) => setTags(e.target.value)}
        placeholder="Add tags (comma separated)"
        className="p-3 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-blue-400 transition-all"
      />

      <button
        type="submit"
        disabled={loading}
        className={`mt-2 bg-blue-600 text-white py-2 rounded-lg font-semibold hover:bg-blue-700 transition-all ${
          loading ? 'opacity-70 cursor-not-allowed' : ''
        }`}
      >
        {loading ? '💾 Saving...' : '📝 Save Note'}
      </button>
    </form>
  );
}
