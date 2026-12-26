import os
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../data")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "faceless.db")

engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class TrendItem(Base):
    __tablename__ = "trends"
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=False)
    source = Column(String)
    url = Column(String)
    score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

class ContentScript(Base):
    __tablename__ = "scripts"
    id = Column(Integer, primary_key=True, autoincrement=True)
    trend_id = Column(Integer)
    title = Column(String, nullable=False)
    hook = Column(Text)
    body = Column(Text)
    cta = Column(Text)
    full_script = Column(Text)
    tags = Column(String)
    status = Column(String, default="draft") # draft, produced, published
    created_at = Column(DateTime, default=datetime.utcnow)

class VideoProduction(Base):
    __tablename__ = "productions"
    id = Column(Integer, primary_key=True, autoincrement=True)
    script_id = Column(Integer)
    video_path = Column(String)
    audio_path = Column(String)
    duration = Column(Float)
    status = Column(String, default="rendered")
    created_at = Column(DateTime, default=datetime.utcnow)

def init_db():
    Base.metadata.create_all(engine)

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully at:", DB_PATH)
