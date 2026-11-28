# EduNexus — School Management System

A modern, role-based School Management System built with **React (Vite)** and **Django REST Framework**.

Designed to stand out from a generic SMS with three signature modules:

1. **Pulse Attendance** — QR-code live sessions, manual override, presence heatmaps  
2. **FeeGuard** — invoice lifecycle, payment recording, overdue scoring  
3. **InsightAI** — composite at-risk scoring from attendance + grades + fees  
4. **Nexus Messaging** — role-scoped announcements and parent–teacher threads  

## Roles & scope

| Role | Capabilities |
|------|----------------|
| Admin | Users, classes, fees, announcements, analytics, InsightAI |
| Teacher | Pulse QR attendance, grades, assignments, class risk |
| Student | Timetable, attendance check-in, assignments, grades, fees |
| Parent | Linked children, FeeGuard payments, messages, InsightAI |

Security: JWT (SimpleJWT) + role-based permission classes + queryset scoping per role.

## Stack

- Backend: Django 5, DRF, SimpleJWT, CORS, SQLite (dev)
- Frontend: React 18, Vite, React Router, Recharts, Framer Motion, qrcode.react

## Quick start

**Node 18+ required** (nvm recommended).

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

API: http://127.0.0.1:8000/api/

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App: http://127.0.0.1:5173

### Demo logins (after `seed_demo`)

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |
| Teacher | `teacher1` | `demo1234` |
| Student | `student1` … `student5` | `demo1234` |
| Parent | `parent1` | `demo1234` (linked to student1) |

## Project layout

```
backend/     Django project (accounts, academics, attendance, fees, assessments, communications, insights)
frontend/    React SPA
```

## Notes for submission

- Do **not** commit secrets; `db.sqlite3`, `venv/`, `node_modules/`, and `.pypkgs/` are gitignored.
- Faculty feedback covered: unique features (Pulse / FeeGuard / InsightAI), clear RBAC scope, secure JWT auth, reliable attendance & fee flows, modern UI.
