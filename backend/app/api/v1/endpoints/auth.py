from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from google.oauth2 import id_token
from google.auth.transport import requests
from app.core.database import get_db
from app.models.user import User
import os

router = APIRouter()


GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID") 


class TokenSchema(BaseModel):
    token: str

@router.post("/google-login")
def google_login(data: TokenSchema, db: Session = Depends(get_db)):
    try:
        idinfo = id_token.verify_oauth2_token(data.token, requests.Request(), GOOGLE_CLIENT_ID)
        
        
        email = idinfo['email']
        
        
        user = db.query(User).filter(User.email == email).first()
        
        
        if not user:
            raise HTTPException(status_code=403, detail="Ovaj email nije registriran kao administrator.")
            
        
        if not user.is_admin:
            raise HTTPException(status_code=403, detail="Nemate administratorske ovlasti.")
            
        
        return {
            "message": "Login uspješan",
            "user": {
                "email": user.email,
                "name": user.full_name,
                "is_admin": True
            }
        }

    except ValueError:
        raise HTTPException(status_code=401, detail="Neispravan Google token")
    except Exception as e:
        print(f"Greška pri loginu: {e}")
        raise HTTPException(status_code=500, detail="Greška na serveru prilikom provjere.")