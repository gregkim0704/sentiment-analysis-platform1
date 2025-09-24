from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float, Table, UniqueConstraint
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

# Association table for many-to-many relationship between Stakeholder and Company
stakeholder_company = Table(
    'stakeholder_company', Base.metadata,
    Column('stakeholder_id', Integer, ForeignKey('stakeholders.id'), primary_key=True),
    Column('company_id', Integer, ForeignKey('companies.id'), primary_key=True)
)

# Association table for many-to-many relationship between Article and Stakeholder
article_stakeholder = Table(
    'article_stakeholder', Base.metadata,
    Column('article_id', Integer, ForeignKey('articles.id'), primary_key=True),
    Column('stakeholder_id', Integer, ForeignKey('stakeholders.id'), primary_key=True)
)

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    hashed_password = Column(String(128), nullable=False)
    role = Column(String(20), nullable=False, default='user')  # admin, user, api_client
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    articles = relationship('Article', back_populates='author')

class Company(Base):
    __tablename__ = 'companies'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text)
    stakeholders = relationship('Stakeholder', secondary=stakeholder_company, back_populates='companies')
    articles = relationship('Article', back_populates='company')
    events = relationship('Event', back_populates='company')

class Stakeholder(Base):
    __tablename__ = 'stakeholders'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    type = Column(String(50), nullable=False)  # e.g., customer, investor, regulator, etc.
    companies = relationship('Company', secondary=stakeholder_company, back_populates='stakeholders')
    articles = relationship('Article', secondary=article_stakeholder, back_populates='stakeholders')
    sentiment_results = relationship('SentimentResult', back_populates='stakeholder')
    events = relationship('Event', back_populates='stakeholder')

class Article(Base):
    __tablename__ = 'articles'
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    source = Column(String(100))
    url = Column(String(255), unique=True, nullable=False)
    published_at = Column(DateTime(timezone=True))
    company_id = Column(Integer, ForeignKey('companies.id'))
    author_id = Column(Integer, ForeignKey('users.id'))
    company = relationship('Company', back_populates='articles')
    author = relationship('User', back_populates='articles')
    stakeholders = relationship('Stakeholder', secondary=article_stakeholder, back_populates='articles')
    sentiment_results = relationship('SentimentResult', back_populates='article')

class Emotion(Base):
    __tablename__ = 'emotions'
    id = Column(Integer, primary_key=True, index=True)
    label = Column(String(30), unique=True, nullable=False)  # e.g., 신뢰, 불안, 기대, 만족, 분노, etc.
    description = Column(Text)
    sentiment_results = relationship('SentimentResult', back_populates='emotion')

class Event(Base):
    __tablename__ = 'events'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    company_id = Column(Integer, ForeignKey('companies.id'))
    stakeholder_id = Column(Integer, ForeignKey('stakeholders.id'))
    company = relationship('Company', back_populates='events')
    stakeholder = relationship('Stakeholder', back_populates='events')

class SentimentResult(Base):
    __tablename__ = 'sentiment_results'
    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, ForeignKey('articles.id'), nullable=False)
    stakeholder_id = Column(Integer, ForeignKey('stakeholders.id'), nullable=False)
    emotion_id = Column(Integer, ForeignKey('emotions.id'), nullable=False)
    score = Column(Float, nullable=False)  # e.g., probability or intensity
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    article = relationship('Article', back_populates='sentiment_results')
    stakeholder = relationship('Stakeholder', back_populates='sentiment_results')
    emotion = relationship('Emotion', back_populates='sentiment_results')
    __table_args__ = (
        UniqueConstraint('article_id', 'stakeholder_id', 'emotion_id', name='uq_sentiment_result'),
    )
