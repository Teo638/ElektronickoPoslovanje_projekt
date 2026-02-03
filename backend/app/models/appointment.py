from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    service_id = Column(Integer, ForeignKey("services.id"))

    guest_name = Column(String, nullable=True)
    guest_email = Column(String, nullable=True)
    
    start_time = Column(DateTime, nullable=False) 
    end_time = Column(DateTime, nullable=False)   
    
    status = Column(String, default="confirmed") 
    
    
    google_event_id = Column(String, nullable=True) 

    user = relationship("User")
    service = relationship("Service")