import spacy
import os
import re
from app.core.database import SessionLocal
from app.models.service import Service

MODEL_PATH = "app/ml_model" 

print(f"Učitavanje AI modela iz: {os.path.abspath(MODEL_PATH)}")

try:
    nlp = spacy.load(MODEL_PATH)
    print("AI Model učitan!")
except Exception as e:
    print(f"Greška modela: {e}. Koristim basic.")
    nlp = spacy.blank("hr") 

def parse_user_message(message: str):
    doc = nlp(message)
    msg_lower = message.lower()
    
    extracted_data = {
        "service": None,
        "date": None,
        "time": None,
        "intent": "unknown",
        "confidence": 0.0
    }

    
    for ent in doc.ents:
        if ent.label_ == "SERVICE":
            extracted_data["service"] = ent.text
        elif ent.label_ == "DATE":
            extracted_data["date"] = ent.text
        elif ent.label_ == "TIME":
            extracted_data["time"] = ent.text
            
    
    if doc.cats:
        best_intent = max(doc.cats, key=doc.cats.get)
        confidence = doc.cats[best_intent]
        
        if confidence > 0.5:
            extracted_data["intent"] = best_intent
            extracted_data["confidence"] = confidence

   
    if any(word in msg_lower for word in ["cijena", "cijene", "cjenik", "košta", "koliko", "pošto", "usluge", "ponuda"]):
        extracted_data["intent"] = "inquiry"
    
    
    elif any(word in msg_lower for word in ["otkaz", "otkaži", "ne mogu doći", "poništi", "stornir"]):
        extracted_data["intent"] = "cancel_appointment"

    
    elif any(word in msg_lower for word in ["slobodni", "termini", "kada", "ima li mjesta", "raspored", "slobodno"]):
        
        if not extracted_data["time"] and not re.search(r'\d{1,2}[:.]\d{2}', msg_lower):
            extracted_data["intent"] = "check_availability"
        else:
            extracted_data["intent"] = "book_appointment"

    
    if not extracted_data["service"]:
        db = SessionLocal()
        try:
            db_services = db.query(Service).filter(Service.is_active == True).all()
            db_services.sort(key=lambda s: len(s.name), reverse=True)

            found_in_db = False
            for s in db_services:
                if s.name.lower() in msg_lower:
                    extracted_data["service"] = s.name 
                    found_in_db = True
                    break 
            
            if not found_in_db:
                if "šišanje" in msg_lower or "sisanje" in msg_lower or "skratiti" in msg_lower: 
                    extracted_data["service"] = "Šišanje"
                elif "feniranje" in msg_lower or "frizura" in msg_lower: 
                    extracted_data["service"] = "Feniranje"
                elif "bojanje" in msg_lower or "farbanje" in msg_lower: 
                    extracted_data["service"] = "Bojanje"
                elif "pramen" in msg_lower or "blajhanje" in msg_lower:
                    extracted_data["service"] = "Pramenovi"

        except Exception as e:
            print(f"Greška kod pretrage usluga u bazi: {e}")
        finally:
            db.close()
    
    
    if not extracted_data["time"]:
        strong_time_match = re.search(r'\b(\d{1,2})[:.](\d{2})\s*(h|sati|sat|pm|am)?\b', msg_lower)
        hour_only_match = re.search(r'\b(\d{1,2})\s*(h|sati|sat|pm|am)\b', msg_lower)
        context_time_match = re.search(r'\b(?:u|oko)\s*(\d{1,2})(?:[:.](\d{2}))?\b', msg_lower)
        safe_number_match = re.search(r'\b(\d{1,2})\b(?!\.)', msg_lower)

        if strong_time_match:
            extracted_data["time"] = f"{strong_time_match.group(1)}:{strong_time_match.group(2)}"
        elif hour_only_match:
            extracted_data["time"] = f"{hour_only_match.group(1)}:00"
        elif context_time_match:
            hour = context_time_match.group(1)
            minute = context_time_match.group(2) if context_time_match.group(2) else "00"
            extracted_data["time"] = f"{hour}:{minute}"
        elif safe_number_match:
            extracted_data["time"] = f"{safe_number_match.group(0)}:00"

    
    if not extracted_data["date"]:
        date_match = re.search(r'\d{1,2}\.\d{1,2}\.?', msg_lower)
        if date_match:
            extracted_data["date"] = date_match.group(0)
        else:
            if "sutra" in msg_lower: extracted_data["date"] = "sutra"
            elif "danas" in msg_lower: extracted_data["date"] = "danas"
            elif "ponedjeljak" in msg_lower: extracted_data["date"] = "ponedjeljak"
            elif "utorak" in msg_lower: extracted_data["date"] = "utorak"
            elif "srijedu" in msg_lower: extracted_data["date"] = "srijeda"
            elif "četvrtak" in msg_lower: extracted_data["date"] = "četvrtak"
            elif "petak" in msg_lower: extracted_data["date"] = "petak"

    
    if extracted_data["intent"] == "unknown" or extracted_data["intent"] is None:
        if any(word in msg_lower for word in ["rezerv", "termin", "naruč", "slobodno", "htio", "želim", "može"]):
            extracted_data["intent"] = "book_appointment"
        elif any(word in msg_lower for word in ["otkaz", "ne mogu", "pomič"]):
            extracted_data["intent"] = "cancel_appointment"
        elif "?" in message or "cijena" in msg_lower or "koliko" in msg_lower:
            extracted_data["intent"] = "inquiry"

    print(f"AI Analiza: {extracted_data}")
    return extracted_data