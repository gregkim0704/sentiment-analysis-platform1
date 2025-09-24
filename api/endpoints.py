from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from models.db_models import User, Company, Stakeholder, Article, Emotion, Event, SentimentResult
from database import get_db
from auth import (
    get_current_active_user,
    get_current_admin,
    get_current_api_client,
    login_for_access_token
)

from pydantic import BaseModel

router = APIRouter()

# --- Pydantic Schemas ---

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    role: str = "user"

class UserRead(BaseModel):
    id: int
    username: str
    email: str
    role: str
    created_at: datetime
    class Config:
        orm_mode = True

class CompanyCreate(BaseModel):
    name: str
    description: Optional[str] = None

class CompanyRead(BaseModel):
    id: int
    name: str
    description: Optional[str]
    class Config:
        orm_mode = True

class StakeholderCreate(BaseModel):
    name: str
    type: str

class StakeholderRead(BaseModel):
    id: int
    name: str
    type: str
    class Config:
        orm_mode = True

class ArticleCreate(BaseModel):
    title: str
    content: str
    source: str
    url: str
    published_at: datetime
    company_id: int
    author_id: Optional[int] = None

class ArticleRead(BaseModel):
    id: int
    title: str
    content: str
    source: str
    url: str
    published_at: datetime
    company_id: int
    author_id: Optional[int]
    class Config:
        orm_mode = True

class EmotionCreate(BaseModel):
    label: str
    description: Optional[str] = None

class EmotionRead(BaseModel):
    id: int
    label: str
    description: Optional[str]
    class Config:
        orm_mode = True

class EventCreate(BaseModel):
    name: str
    description: Optional[str] = None
    timestamp: datetime
    company_id: int
    stakeholder_id: int

class EventRead(BaseModel):
    id: int
    name: str
    description: Optional[str]
    timestamp: datetime
    company_id: int
    stakeholder_id: int
    class Config:
        orm_mode = True

class SentimentResultCreate(BaseModel):
    article_id: int
    stakeholder_id: int
    emotion_id: int
    score: float
    timestamp: datetime

class SentimentResultRead(BaseModel):
    id: int
    article_id: int
    stakeholder_id: int
    emotion_id: int
    score: float
    timestamp: datetime
    class Config:
        orm_mode = True

# --- Auth Endpoints ---

from fastapi.security import OAuth2PasswordRequestForm

@router.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    return login_for_access_token(form_data, db)

# --- User Endpoints ---

from auth import get_password_hash

@router.post("/users/", response_model=UserRead, status_code=201)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=get_password_hash(user.password),
        role=user.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.get("/users/me", response_model=UserRead)
def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user

@router.get("/users/", response_model=List[UserRead])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    users = db.query(User).offset(skip).limit(limit).all()
    return users

# --- Company Endpoints ---

@router.post("/companies/", response_model=CompanyRead, status_code=201)
def create_company(company: CompanyCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    new_company = Company(**company.dict())
    db.add(new_company)
    db.commit()
    db.refresh(new_company)
    return new_company

@router.get("/companies/", response_model=List[CompanyRead])
def list_companies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Company).offset(skip).limit(limit).all()

@router.get("/companies/{company_id}", response_model=CompanyRead)
def get_company(company_id: int, db: Session = Depends(get_db)):
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company

# --- Stakeholder Endpoints ---

@router.post("/stakeholders/", response_model=StakeholderRead, status_code=201)
def create_stakeholder(stakeholder: StakeholderCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    new_stakeholder = Stakeholder(**stakeholder.dict())
    db.add(new_stakeholder)
    db.commit()
    db.refresh(new_stakeholder)
    return new_stakeholder

@router.get("/stakeholders/", response_model=List[StakeholderRead])
def list_stakeholders(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Stakeholder).offset(skip).limit(limit).all()

# --- Article Endpoints ---

@router.post("/articles/", response_model=ArticleRead, status_code=201)
def create_article(article: ArticleCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    new_article = Article(**article.dict())
    db.add(new_article)
    db.commit()
    db.refresh(new_article)
    return new_article

@router.get("/articles/", response_model=List[ArticleRead])
def list_articles(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Article).offset(skip).limit(limit).all()

# --- Emotion Endpoints ---

@router.post("/emotions/", response_model=EmotionRead, status_code=201)
def create_emotion(emotion: EmotionCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    new_emotion = Emotion(**emotion.dict())
    db.add(new_emotion)
    db.commit()
    db.refresh(new_emotion)
    return new_emotion

@router.get("/emotions/", response_model=List[EmotionRead])
def list_emotions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Emotion).offset(skip).limit(limit).all()

# --- Event Endpoints ---

@router.post("/events/", response_model=EventRead, status_code=201)
def create_event(event: EventCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    new_event = Event(**event.dict())
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    return new_event

@router.get("/events/", response_model=List[EventRead])
def list_events(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Event).offset(skip).limit(limit).all()

# --- SentimentResult Endpoints ---

@router.post("/sentiments/", response_model=SentimentResultRead, status_code=201)
def create_sentiment(sentiment: SentimentResultCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_api_client)):
    new_sentiment = SentimentResult(**sentiment.dict())
    db.add(new_sentiment)
    db.commit()
    db.refresh(new_sentiment)
    return new_sentiment

@router.get("/sentiments/", response_model=List[SentimentResultRead])
def list_sentiments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(SentimentResult).offset(skip).limit(limit).all()

# --- Health Check ---

@router.get("/health")
def health():
    return {"status": "ok"}
