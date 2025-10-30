from sqlalchemy.orm import Session
from . import models
import json

from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

# User functions
def create_user(db: Session, username: str, password: str):
    hashed = get_password_hash(password)
    user = models.User(username=username, hashed_password=hashed)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

# Notes
def create_note(db: Session, title: str, content: str, embedding_list: list, owner_id: int, tags: list):
    tags_str = ','.join([t.strip() for t in tags]) if tags else None
    note = models.Note(title=title, content=content, embedding=json.dumps(embedding_list), tags=tags_str, owner_id=owner_id)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def get_notes(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Note).offset(skip).limit(limit).all()


def get_notes_by_owner(db: Session, owner_id: int):
    return db.query(models.Note).filter(models.Note.owner_id == owner_id).all()


def get_all_embeddings(db: Session):
    rows = db.query(models.Note).all()
    result = []
    for r in rows:
        emb = None
        if r.embedding:
            try:
                emb = json.loads(r.embedding)
            except Exception:
                emb = None
        result.append({
            'id': r.id,
            'title': r.title,
            'content': r.content,
            'embedding': emb,
            'tags': r.tags,
            'created_at': r.created_at
        })
    return result
