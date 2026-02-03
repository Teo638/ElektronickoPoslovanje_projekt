import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import urllib.parse 



SENDER_EMAIL = os.getenv("MAIL_USERNAME")
SENDER_PASSWORD = os.getenv("MAIL_PASSWORD")
APP_DISPLAY_NAME = "AI Salon Asistent"

def generate_google_calendar_link(service_name, start_time_str, end_time_str):
    
    
    pass 

def send_confirmation_email(to_email: str, service_name: str, date_str: str, google_link: str):
    try:
        msg = MIMEMultipart()
        msg['From'] = f"{APP_DISPLAY_NAME} <{SENDER_EMAIL}>"
        msg['To'] = to_email
        msg['Subject'] = f"Potvrda rezervacije: {service_name}"

        
        body = f"""
        <html>
          <body>
            <p>Poštovani/a,</p>
            <p>Vaša rezervacija za uslugu <b>{service_name}</b> je uspješno potvrđena.</p>
            <p> <b>Vrijeme termina:</b> {date_str}</p>
            <br>
            <p>Kliknite na link ispod da spremite termin u svoj kalendar:</p>
            <p><a href="{google_link}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Dodaj u Google Kalendar</a></p>
            <br>
            <p>Vidimo se!</p>
            <p>Vaš AI Asistent</p>
          </body>
        </html>
        """

        msg.attach(MIMEText(body, 'html')) 

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, to_email, text)
        server.quit()
        
        print(f"Email poslan na {to_email}")
        return True
    except Exception as e:
        print(f"Greška maila: {e}")
        return False

def send_cancellation_email(to_email: str, service_name: str, date_str: str, start_time):
    
    try:
        msg = MIMEMultipart()
        msg['From'] = f"{APP_DISPLAY_NAME} <{SENDER_EMAIL}>"
        msg['To'] = to_email
        msg['Subject'] = f"OTKAZANO: {service_name} ({date_str})"

        
        day_link = start_time.strftime("https://calendar.google.com/calendar/r/day/%Y/%m/%d")

        body = f"""
        <html>
          <body style="font-family: Arial, sans-serif;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
                <h2 style="color: #e53935;">Termin je otkazan</h2>
                <p>Poštovani/a,</p>
                <p>Ovim putem potvrđujemo da je Vaš termin otkazan na Vaš zahtjev.</p>
                
                <div style="background-color: #f9f9f9; padding: 15px; margin: 20px 0; border-radius: 5px;">
                    <p style="margin: 0;"><b>Usluga:</b> {service_name}</p>
                    <p style="margin: 5px 0 0 0;"><b>Vrijeme:</b> {date_str}</p>
                </div>

                <p>Budući da ste termin spremili u svoj Google Kalendar, molimo vas da ga uklonite ručno.</p>
                
                <a href="{day_link}" style="background-color: #757575; color: white; padding: 12px 20px; text-decoration: none; border-radius: 5px; display: inline-block; font-weight: bold;">
                    Otvori kalendar za brisanje
                </a>
                
                
            </div>
          </body>
        </html>
        """

        msg.attach(MIMEText(body, 'html'))

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, to_email, text)
        server.quit()
        
        print(f"Cancellation email sent to {to_email}")
        return True
    except Exception as e:
        print(f"Greška kod slanja maila za otkazivanje: {e}")
        return False

