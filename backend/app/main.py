from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware 
from app.models import user, appointment, service
from app.core.database import engine
from app.api.v1.endpoints import chat, auth 


user.Base.metadata.create_all(bind=engine)
appointment.Base.metadata.create_all(bind=engine)
service.Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Scheduler")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"]) 

@app.get("/")
def read_root():
    return {"message": "Sustav je spreman!"}