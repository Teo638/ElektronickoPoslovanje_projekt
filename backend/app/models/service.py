from sqlalchemy import Column, Integer, String, Float
from app.core.database import Base

class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True) 
    duration_minutes = Column(Integer) 
    price = Column(Float) 