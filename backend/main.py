import os
from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session
from . import database, models, crud, embeddings
from datetime import timedelta, datetime, timezone
from jose import JWTError, jwt
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# ✅ Add this:
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://localhost:3000"] for stricter control
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# load environment variables

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY', 'aace8e2655accb51c9cefbe1c1d4c2296a2ed16cc19765a165493db0e1973c6c')
ALGORITHM = os.getenv('ALGORITHM', 'HS256')
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '60'))

# create DB tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Mini AI Notes Manager with Auth & Tags")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

# Pydantic schemas
class NoteIn(BaseModel):
    title: str
    content: str
    tags: Optional[List[str]] = []

class NoteOut(BaseModel):
    id: int
    title: str
    content: str
    created_at: Optional[str]

class SearchIn(BaseModel):
    query: str
    top_k: Optional[int] = 5

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class UserIn(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str


def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Auth helpers
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    user = crud.get_user_by_username(db, username=token_data.username)
@app.post('/auth/register', response_model=UserOut)
def register(user_in: UserIn, db: Session = Depends(get_db)):
    return user

@app.post('/auth/register', response_model=dict)
def register(user_in: UserIn, db: Session = Depends(get_db)):
    existing = crud.get_user_by_username(db, user_in.username)
    if existing:
        raise HTTPException(status_code=400, detail='username already exists')
    user = crud.create_user(db, user_in.username, user_in.password)
    return {'username': user.username, 'id': user.id}

@app.post('/auth/token', response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_username(db, form_data.username)
    if not user or not crud.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail='Incorrect username or password')
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post('/notes', response_model=NoteOut)
def create_note_endpoint(note_in: NoteIn, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if not note_in.title or not note_in.content:
        raise HTTPException(status_code=400, detail='title and content required')
    combined = note_in.title + '\n' + note_in.content
    emb = embeddings.embed_text(combined)
    note = crud.create_note(db, note_in.title, note_in.content, emb, current_user.id, note_in.tags)
    return {
        'id': note.id,
        'title': note.title,
        'content': note.content,
        'created_at': note.created_at.isoformat() if note.created_at else None
    }

@app.get('/notes', response_model=List[NoteOut])
def list_notes(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    notes = crud.get_notes_by_owner(db, current_user.id)
    out = []
    for n in notes:
        out.append({'id': n.id, 'title': n.title, 'content': n.content, 'created_at': n.created_at.isoformat() if n.created_at else None})
    return out

@app.post('/search')
def search_notes(search_in: SearchIn, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if not search_in.query:
        raise HTTPException(status_code=400, detail='query required')
    qemb = embeddings.embed_text(search_in.query)
    rows = crud.get_all_embeddings(db)
    # filter to current user's notes only
    rows = [r for r in rows if r.get('id') and db.query(models.Note).filter(models.Note.id==r['id'], models.Note.owner_id==current_user.id).first()]
    # compute similarity
    scored = []
    for r in rows:
        if r['embedding'] is None:
            continue
        score = embeddings.cosine_sim(qemb, r['embedding'])
        scored.append((score, r))
    scored.sort(key=lambda x: x[0], reverse=True)
    top = [
        {
            'id': r['id'],
            'title': r['title'],
            'content': r['content'],
            'score': s,
            'tags': r.get('tags')
        } for s, r in scored[: search_in.top_k]
    ]
    return {'query': search_in.query, 'results': top}

@app.get("/")
def home():
    return {"message": "Mini AI Notes Manager backend is running 🚀"}

@app.get("/api")
def api_root():
    return {"message": "API root - backend is live ✅"}
