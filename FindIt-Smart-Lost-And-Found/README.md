# FindIt - Smart Lost & Found Portal (Full-Stack)

Full-stack web application built with **HTML, CSS, Vanilla JavaScript, Python (Flask), and MySQL** including **Claim & Founder Contact Modal** and **Claim History**.

## Quick Start
1. Ensure MySQL server is running (credentials pre-configured in `backend/.env` for database `abhi`).
2. Install dependencies & run backend:
   ```bash
   cd backend
   pip install -r requirements.txt
   python app.py
   ```
   *(On startup, `db.py` automatically creates the `abhi` database, `users`, `items`, and `claims` tables, and inserts sample items if empty.)*
3. Open `http://127.0.0.1:5000` in your browser.
