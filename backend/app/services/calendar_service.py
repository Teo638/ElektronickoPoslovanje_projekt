import os
import datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from datetime import timedelta
import dateutil.parser

SCOPES = ['https://www.googleapis.com/auth/calendar']

WORKING_HOURS = {
    0: (9, 17), 
    1: (9, 17), 
    2: (9, 17), 
    3: (9, 17), 
    4: (9, 17), 
    5: (9, 17), 
    6: None     
}

def get_calendar_service():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            raise Exception("Problem s tokenom. Pokreni setup_calendar.py ponovno.")
    return build('calendar', 'v3', credentials=creds)

def is_within_working_hours(start_time: datetime.datetime, end_time: datetime.datetime):
    """Provjerava je li termin unutar radnog vremena."""
    day_of_week = start_time.weekday()
    hours = WORKING_HOURS.get(day_of_week)
    
    if hours is None:
        return False, "Nedjeljom ne radimo."
    
    open_hour, close_hour = hours
    
    
    start_minutes = start_time.hour * 60 + start_time.minute
    end_minutes = end_time.hour * 60 + end_time.minute
    
    open_minutes = open_hour * 60
    close_minutes = close_hour * 60
    
    if start_minutes < open_minutes:
        return False, f"Salon se otvara tek u {open_hour}:00."
        
    if end_minutes > close_minutes:
        return False, f"Salon se zatvara u {close_hour}:00."
        
    return True, ""

def check_availability(start_time, end_time):
    service = get_calendar_service()
    
    if start_time.tzinfo is not None:
        time_min = start_time.isoformat()
        time_max = end_time.isoformat()
    else:
        time_min = start_time.isoformat() + 'Z'
        time_max = end_time.isoformat() + 'Z'
        
    print(f"Checking availability: {time_min} to {time_max}")
    
    events_result = service.events().list(
        calendarId='primary', 
        timeMin=time_min, 
        timeMax=time_max, 
        singleEvents=True, 
        orderBy='startTime'
    ).execute()
    
    events = events_result.get('items', [])
    if not events:
        return True
    return False

def create_calendar_event(summary, start_time, end_time, client_email=None):
    service = get_calendar_service()
    event = {
        'summary': summary,
        'start': {'dateTime': start_time.isoformat(), 'timeZone': 'Europe/Zagreb'},
        'end': {'dateTime': end_time.isoformat(), 'timeZone': 'Europe/Zagreb'},
        'reminders': {'useDefault': False, 'overrides': [{'method': 'email', 'minutes': 24 * 60}, {'method': 'popup', 'minutes': 30}]},
    }
    event = service.events().insert(calendarId='primary', body=event).execute()
    return event.get('id'), event.get('htmlLink')

def delete_calendar_event(event_id: str):
    try:
        service = get_calendar_service()
        service.events().delete(calendarId='primary', eventId=event_id).execute()
        print(f"Događaj {event_id} obrisan iz Google Kalendara.")
        return True
    except Exception as e:
        print(f"Greška kod brisanja s Googlea: {e}")
        return False

def get_free_slots_for_day(date_obj: datetime.datetime, duration_minutes: int = 30):
    
    service = get_calendar_service()
    
    
    day_start = date_obj.replace(hour=0, minute=0, second=0, microsecond=0)
    day_end = date_obj.replace(hour=23, minute=59, second=59)
    
    day_of_week = day_start.weekday()
    hours = WORKING_HOURS.get(day_of_week)
    
    if hours is None:
        return [] 
        
    open_h, close_h = hours
    
    
    if day_start.tzinfo is not None:
        time_min = day_start.isoformat()
        time_max = day_end.isoformat()
    else:
        time_min = day_start.isoformat() + 'Z'
        time_max = day_end.isoformat() + 'Z'
    
    events_result = service.events().list(
        calendarId='primary', timeMin=time_min, timeMax=time_max, singleEvents=True, orderBy='startTime'
    ).execute()
    busy_events = events_result.get('items', [])
    
    free_slots = []
    
    
    current_slot = day_start.replace(hour=open_h, minute=0)
    
    closing_time = day_start.replace(hour=close_h, minute=0)
    
    
    step_minutes = 30 
    
    while current_slot < closing_time:
        
        slot_end = current_slot + timedelta(minutes=duration_minutes)
        
 
        if slot_end > closing_time:
            break

        
        is_clash = False
        for event in busy_events:
            start_str = event['start'].get('dateTime', event['start'].get('date'))
            end_str = event['end'].get('dateTime', event['end'].get('date'))
            
            ev_start = dateutil.parser.parse(start_str)
            ev_end = dateutil.parser.parse(end_str)
            
            
            if current_slot.tzinfo is None and ev_start.tzinfo is not None:
                current_slot = current_slot.replace(tzinfo=ev_start.tzinfo)
                slot_end = slot_end.replace(tzinfo=ev_start.tzinfo)
            elif current_slot.tzinfo is not None and ev_start.tzinfo is None:
                ev_start = ev_start.replace(tzinfo=current_slot.tzinfo)
                ev_end = ev_end.replace(tzinfo=current_slot.tzinfo)

            
            if current_slot < ev_end and slot_end > ev_start:
                is_clash = True
                break
        
        if not is_clash:
            free_slots.append(current_slot.strftime("%H:%M"))
        
        
        current_slot += timedelta(minutes=step_minutes)
            
    return free_slots