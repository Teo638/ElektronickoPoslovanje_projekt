from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session, joinedload
from datetime import datetime, timedelta
import dateparser
import urllib.parse
import json
import traceback

from app.core.database import get_db, SessionLocal
from app.services.ai_agent import parse_user_message
from app.services.calendar_service import check_availability, create_calendar_event, delete_calendar_event, is_within_working_hours, get_free_slots_for_day
from app.services.email_service import send_confirmation_email, send_cancellation_email
from app.models.appointment import Appointment
from app.models.service import Service
from app.models.user import User

router = APIRouter()


class ServiceSchema(BaseModel):
    name: str
    duration_minutes: int
    price: float

@router.get("/services_list")
def get_services_list(db: Session = Depends(get_db)):
    """Vraća listu aktivnih usluga."""
    services = db.query(Service).filter(Service.is_active == True).order_by(Service.id.asc()).all()
    return services

@router.get("/services_all")
def get_all_services(db: Session = Depends(get_db)):
    """Vraća sve usluge (za admina)."""
    services = db.query(Service).order_by(Service.id.asc()).all()
    return services

@router.post("/services")
def create_service(service: ServiceSchema, db: Session = Depends(get_db)):
    """Dodavanje nove usluge."""
    new_service = Service(
        name=service.name,
        duration_minutes=service.duration_minutes,
        price=service.price,
        is_active=True
    )
    db.add(new_service)
    db.commit()
    db.refresh(new_service)
    return new_service

@router.put("/services/{service_id}")
def update_service(service_id: int, service: ServiceSchema, db: Session = Depends(get_db)):
    """Ažuriranje usluge."""
    db_service = db.query(Service).filter(Service.id == service_id).first()
    if not db_service:
        raise HTTPException(status_code=404, detail="Usluga nije pronađena")
    
    db_service.name = service.name
    db_service.duration_minutes = service.duration_minutes
    db_service.price = service.price
    
    db.commit()
    return {"message": "Usluga ažurirana"}

@router.patch("/services/{service_id}/toggle")
def toggle_service(service_id: int, db: Session = Depends(get_db)):
    """Aktivacija / Deaktivacija usluge."""
    db_service = db.query(Service).filter(Service.id == service_id).first()
    if not db_service:
        raise HTTPException(status_code=404, detail="Usluga nije pronađena")
    
    db_service.is_active = not db_service.is_active
    db.commit()
    return {"message": "Status usluge promijenjen"}

@router.delete("/services/{service_id}")
def delete_service(service_id: int, db: Session = Depends(get_db)):
    """Brisanje usluge (postavlja service_id na NULL u starim terminima)."""
    db_service = db.query(Service).filter(Service.id == service_id).first()
    if not db_service:
        raise HTTPException(status_code=404, detail="Usluga nije pronađena")
    
    linked_appointments = db.query(Appointment).filter(Appointment.service_id == service_id).all()
    for app in linked_appointments:
        app.service_id = None
        
    db.delete(db_service)
    db.commit()
    return {"message": "Usluga obrisana"}

# -------------------------------------------------------

def process_chat_logic(message: str, user_email: str, user_name: str, db: Session):
    print(f"Procesiram poruku: {message} | Ime: {user_name} | Email: {user_email}")
    
    ai_data = parse_user_message(message)
    intent = ai_data.get("intent")
    
    
    if intent == "check_availability":
        date_text = ai_data.get("date")
        service_name = ai_data.get("service")

        if not date_text:
            return "Za koji datum želite provjeriti slobodne termine? (npr. 'slobodni termini sutra')"

        try:
            settings = {'TIMEZONE': 'Europe/Zagreb', 'RETURN_AS_TIMEZONE_AWARE': True, 'PREFER_DATES_FROM': 'future'}
            parsed_date = dateparser.parse(date_text, languages=['hr'], settings=settings)
            
            if not parsed_date:
                return f"Nisam uspio razumjeti datum '{date_text}'."

            duration = 30
            if service_name:
                 db_service = db.query(Service).filter(Service.name == service_name, Service.is_active == True).first()
                 if not db_service:
                    s_lower = service_name.lower()
                    if "šišanje" in s_lower:
                        if "muško" in s_lower: db_service = db.query(Service).filter(Service.name == "Muško šišanje", Service.is_active == True).first()
                        elif "žensko" in s_lower: db_service = db.query(Service).filter(Service.name == "Žensko šišanje", Service.is_active == True).first()
                        else: db_service = db.query(Service).filter(Service.name == "Šišanje", Service.is_active == True).first()
                    elif "brijanje" in s_lower: db_service = db.query(Service).filter(Service.name == "Brijanje", Service.is_active == True).first()
                    elif "bojanje" in s_lower or "pramen" in s_lower: db_service = db.query(Service).filter(Service.name == "Bojanje", Service.is_active == True).first()
                 
                 if db_service:
                     duration = db_service.duration_minutes
            
            free_slots = get_free_slots_for_day(parsed_date, duration)
            
            date_fmt = parsed_date.strftime('%d.%m.')
            if free_slots:
                return f"Slobodni termini za {date_fmt} su: {', '.join(free_slots)}."
            else:
                return f"Nažalost, za {date_fmt} nemamo slobodnih termina."

        except Exception as e:
            print(f"Greška kod provjere termina: {e}")
            return "Dogodila se greška prilikom provjere rasporeda."
   

    elif intent == "book_appointment":
        raw_service_name = ai_data.get("service")
        date_text = ai_data.get("date")
        time_text = ai_data.get("time")
        
        if not raw_service_name or not date_text or not time_text:
            return "Koju uslugu želite i kada? (npr. 'Šišanje sutra u 16h')"

        
        db_service = db.query(Service).filter(Service.name == raw_service_name, Service.is_active == True).first()
        
        if not db_service and raw_service_name:
            s_lower = raw_service_name.lower()
            if "šišanje" in s_lower: 
                 if "muško" in s_lower:
                     db_service = db.query(Service).filter(Service.name == "Muško šišanje", Service.is_active == True).first()
                 elif "žensko" in s_lower:
                     db_service = db.query(Service).filter(Service.name == "Žensko šišanje", Service.is_active == True).first()
                 else:
                     db_service = db.query(Service).filter(Service.name == "Šišanje", Service.is_active == True).first()
            elif "brijanje" in s_lower:
                 db_service = db.query(Service).filter(Service.name == "Brijanje", Service.is_active == True).first()
            elif "bojanje" in s_lower or "pramen" in s_lower or "farbanje" in s_lower:
                 db_service = db.query(Service).filter(Service.name == "Bojanje", Service.is_active == True).first()
                 if not db_service:
                     db_service = db.query(Service).filter(Service.name == "Pramenovi", Service.is_active == True).first()
        
        if not db_service:
            all_services = db.query(Service).filter(Service.is_active == True).all()
            if all_services:
                service_names = ", ".join([s.name for s in all_services])
                return f"Žao mi je, uslugu '{raw_service_name}' ne prepoznajem. Nudimo: {service_names}."
            else:
                return f"Žao mi je, trenutno nemamo definiranih usluga."
        
        official_service_name = db_service.name
        service_id = db_service.id
        duration = db_service.duration_minutes
        

        try:
           
            temp_time = time_text.lower().replace("sati", "").replace("h", "").replace("sat", "").strip()
            if temp_time.isdigit():
                clean_time = f"{temp_time}:00"
            else:
                clean_time = temp_time 
            
            full_time_string = f"{date_text} {clean_time}"
            
            settings = {'TIMEZONE': 'Europe/Zagreb', 'RETURN_AS_TIMEZONE_AWARE': True, 'PREFER_DATES_FROM': 'future'}
            parsed_date = dateparser.parse(full_time_string, languages=['hr'], settings=settings)
            
            if not parsed_date:
                return f"Nisam uspio razumjeti datum '{full_time_string}'. Molim napišite npr. 'sutra u 16:00'."

            if parsed_date.replace(tzinfo=None) < datetime.now():
                 return "Ne mogu zakazati termin u prošlosti."

            
            end_time = parsed_date + timedelta(minutes=duration)
            
            is_open, reason = is_within_working_hours(parsed_date, end_time)
            if not is_open:
                return f"Nažalost, tada ne radimo. {reason} (Radno vrijeme: Pon-Sub 09-17h)"


            
            
            free_slots_list = get_free_slots_for_day(parsed_date, duration)
            
            requested_time_str = parsed_date.strftime("%H:%M")
            
            if requested_time_str not in free_slots_list:
                 msg = f"Žao mi je, termin u {requested_time_str} nije dostupan ili se ne uklapa u raspored."
                 if free_slots_list:
                     msg += f" Slobodni termini za taj dan su: {', '.join(free_slots_list)}."
                 else:
                     msg += " Taj dan smo nažalost popunjeni."
                 return msg
            
            is_free = check_availability(parsed_date, end_time)
            
            if is_free:
                date_str_formatted = parsed_date.strftime('%d.%m. u %H:%M')

                google_event_id, _ = create_calendar_event(
                    summary=f"Rezervacija: {official_service_name} ({user_email if user_email else 'Guest'})",
                    start_time=parsed_date,
                    end_time=end_time,
                    client_email=user_email
                )
                
                try:
                    new_appointment = Appointment(
                        user_id=None, 
                        service_id=service_id, 
                        start_time=parsed_date.replace(tzinfo=None), 
                        end_time=end_time.replace(tzinfo=None),
                        status="confirmed",
                        google_event_id=google_event_id,    
                        guest_name=user_name,  
                        guest_email=user_email
                    )
                    db.add(new_appointment)
                    db.commit()
                    print("Termin spremljen u PostgreSQL bazu.")
                except Exception as e:
                    print(f"Greška kod spremanja u bazu: {e}")

                msg = f"Super! Termin za {official_service_name} je rezerviran za {date_str_formatted}."

                if user_email:
                    fmt_url = "%Y%m%dT%H%M00"
                    start_url = parsed_date.strftime(fmt_url)
                    end_url = end_time.strftime(fmt_url)
                    
                    google_link = (
                        f"https://www.google.com/calendar/render?action=TEMPLATE"
                        f"&text={urllib.parse.quote(f'Termin: {official_service_name}')}"
                        f"&dates={start_url}/{end_url}"
                        f"&details={urllib.parse.quote('AI Rezervacija')}"
                        f"&ctz=Europe/Zagreb" 
                    )

                    send_confirmation_email(user_email, official_service_name, date_str_formatted, google_link)
                    msg += f" Potvrda je poslana na {user_email}."
                
                return msg
            else:
                
                return f"Žao mi je, termin u {parsed_date.strftime('%H:%M')} je već zauzet."

        except Exception as e:
            print(f"GREŠKA LOGIKE: {e}")
            traceback.print_exc()
            return "Dogodila se tehnička greška."

    elif intent == "inquiry":
        services = db.query(Service).filter(Service.is_active == True).all()
        if not services:
            return "Trenutno nemamo aktivnih usluga u cjeniku."
        price_list = ", ".join([f"{s.name} ({s.price} KM)" for s in services])
        return f"Cijene naših usluga: {price_list}. Želite li rezervirati termin?"

    elif intent == "cancel_appointment":
        if not user_email:
            return "Kako bih pronašao vašu rezervaciju, molim vas upišite e-mail adresu s kojom ste rezervirali."
        
        appointment_to_cancel = db.query(Appointment).filter(
            Appointment.guest_email == user_email,
            Appointment.start_time > datetime.now(), 
            Appointment.status == "confirmed"
        ).first() 
        
        if not appointment_to_cancel:
            return f"Nisam pronašao aktivne rezervacije na e-mail {user_email}. Jeste li sigurni da ste koristili taj mail?"

        service_name = appointment_to_cancel.service.name if appointment_to_cancel.service else "Rezervacija"
        date_str = appointment_to_cancel.start_time.strftime('%d.%m. u %H:%M')
        start_time_obj = appointment_to_cancel.start_time
        
        if appointment_to_cancel.google_event_id:
            delete_calendar_event(appointment_to_cancel.google_event_id)
            
        db.delete(appointment_to_cancel)
        db.commit()
        
        print(f"Otkazan termin za {user_email}")

        send_cancellation_email(user_email, service_name, date_str, start_time_obj)
        
        return f"Vaša rezervacija za {date_str} je uspješno otkazana. Poslao sam vam potvrdu na e-mail."

    else:
        return "Nisam siguran kako pomoći. Mogu zakazati termin (npr. 'Šišanje sutra') ili reći cijene."

class ChatRequest(BaseModel):
    message: str
    user_email: str = None
    user_name: str = None

@router.post("/message")
async def chat_http(request: ChatRequest, db: Session = Depends(get_db)):
    response_text = process_chat_logic(request.message, request.user_email, request.user_name, db)
    return {"response": response_text}

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    print("WS: Novi zahtjev za spajanje...") 
    try:
        await websocket.accept()
    except Exception as e:
        return

    db = SessionLocal() 
    user_email = None 
    try:
        while True:
            data = await websocket.receive_text()
            try:
                msg_json = json.loads(data)
                user_message = msg_json.get("message")
                if msg_json.get("email"): user_email = msg_json.get("email")
                user_name = msg_json.get("name")
            except:
                user_message = data
                user_name = None

            response_text = process_chat_logic(user_message, user_email, user_name, db)
            await websocket.send_text(response_text)
            
    except WebSocketDisconnect:
        pass
    finally:
        db.close()

@router.get("/appointments")
def get_all_appointments(show_history: bool = False, db: Session = Depends(get_db)):
    query = db.query(Appointment).options(joinedload(Appointment.service))
    now = datetime.now()
    if show_history:
        appointments = query.order_by(Appointment.start_time.desc()).all()
    else:
        appointments = query.filter(Appointment.start_time >= now).order_by(Appointment.start_time.asc()).all()
    return appointments

@router.delete("/appointments/{appointment_id}")
def delete_appointment(appointment_id: int, db: Session = Depends(get_db)):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment: return {"error": "Termin nije pronađen"}
    
    if appointment.guest_email:
        try:
            service_name = appointment.service.name if appointment.service else "Rezervirani termin"
            date_str = appointment.start_time.strftime('%d.%m. u %H:%M')
            send_cancellation_email(appointment.guest_email, service_name, date_str, appointment.start_time)
        except: pass

    if appointment.google_event_id:
        delete_calendar_event(appointment.google_event_id)

    db.delete(appointment)
    db.commit()
    return {"message": "Termin obrisan"}