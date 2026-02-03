

##  UPUTE ZA POKRETANJE



### 1. Preduvjeti (Instalirati prije svega)
*   **Python** (verzija 3.10 ili novija)
*   **Node.js** (za Frontend)
*   **PostgreSQL** (Baza podataka)

### 2. Priprema Baze Podataka
1.  Otvorite **pgAdmin** ili terminal.
2.  Kreirajte novu, praznu bazu podataka pod nazivom `ai_scheduler_db`.
    *   SQL naredba: `CREATE DATABASE ai_scheduler_db;`

---

### 3. Backend Setup
Sve naredbe izvršavajte unutar `backend` foldera.

1.  **Otvorite terminal u mapi `backend`.**
2.  **Kreirajte virtualno okruženje:**
    *   Windows: `python -m venv venv`
    *   Mac/Linux: `python3 -m venv venv`
3.  **Aktivirajte okruženje:**
    *   Windows: `venv\Scripts\activate`
    *   Mac/Linux: `source venv/bin/activate`
4.  **Instalirajte pakete:**
    
    pip install -r requirements.txt
    
5.  **Konfiguracija okruženja (.env):**
    *   Kopirajte datoteku `.env.example` i preimenujte kopiju u `.env`.
    *   Otvorite `.env` i upišite svoje podatke:
        *   `DATABASE_URL`: 
        *   `MAIL_USERNAME` / `PASSWORD`: 
6.  **Google Kalendar Setup :**
    Aplikacija zahtijeva pristup vašem kalendaru.
    *   Otiđite na [Google Cloud Console](https://console.cloud.google.com/).
    *   Kreirajte novi projekt i omogućite "Google Calendar API".
    *   Pod "OAuth consent screen" dodajte svoj email u "Test Users".
    *   Pod "Credentials" kreirajte "OAuth Client ID" (Desktop app) i preuzmite JSON.
    *   Preimenujte taj file u `credentials.json` i stavite ga u `backend` folder.
    *   Pokrenite autorizaciju:
        
        python setup_calendar.py
        

7.  **AI model :**
Skinuti model i unzipovati u folder backend/app/ml_model
---

### 4. Frontend Setup
Sve naredbe izvršavajte unutar `frontend` foldera.

1.  **Otvorite novi terminal u mapi `frontend`.**
2.  **Instalirajte pakete:**
    npm install
    

---

### 5. Pokretanje Aplikacije

Trebat će vam dva terminala.

**Terminal 1 (Backend):**
Osigurajte da je venv aktiviran i pokrenite:
uvicorn app.main:app --host 0.0.0.0 --reload

**Terminal 2 (Frontend):**
npm run dev