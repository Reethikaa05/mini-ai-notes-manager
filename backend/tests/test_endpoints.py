import pytest
from httpx import AsyncClient
from backend import main
from backend import database
import os

# Use a temporary DB path for tests
os.environ['DATABASE_URL'] = 'sqlite:///./test_notes.db'

@pytest.mark.asyncio
async def test_register_and_create_note(tmp_path):
    async with AsyncClient(app=main.app, base_url='http://test') as ac:
        # register
        r = await ac.post('/auth/register', json={'username':'testuser','password':'testpass'})
        assert r.status_code == 200
        # login
        data = {'username':'testuser','password':'testpass'}
        r = await ac.post('/auth/token', data=data)
        assert r.status_code == 200
        token = r.json().get('access_token')
        assert token
        headers = {'Authorization': f'Bearer {token}' }
        # create note
        r = await ac.post('/notes', json={'title':'hello','content':'world','tags':['a','b']}, headers=headers)
        assert r.status_code == 200
        # search
        r = await ac.post('/search', json={'query':'hello', 'top_k':1}, headers=headers)
        assert r.status_code == 200
        res = r.json()
        assert 'results' in res
