from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv
from pathlib import Path


env_path = Path(__file__).resolve().parent.parent.parent / ".env"

print(f"Tražim .env datoteku na: {env_path}")
load_dotenv(dotenv_path=env_path)


DATABASE_URL = os.getenv("DATABASE_URL")


if DATABASE_URL:
    masked_url = DATABASE_URL.split("@")[-1] 
    print(f" Učitan DATABASE_URL: ...@{masked_url}")
else:
    
    print("GREŠKA: DATABASE_URL nije pronađen u .env datoteci!")
    

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()