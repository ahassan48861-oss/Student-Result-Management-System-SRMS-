# Student Result Management System
### FYP Hub — Project #1 | Python · Flask · SQLite · Bootstrap 5

---

## Quick Start

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate it
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open your browser → **http://127.0.0.1:5000**

**Login:** `admin` / `admin123`

---

## Features
- ✅ Secure admin login with hashed passwords
- ✅ Add, edit, delete students
- ✅ Add, edit, delete subjects with custom pass marks
- ✅ Enter and update marks per student per subject
- ✅ Auto grade calculation (A+ → F), GPA, Pass/Fail
- ✅ Full result view per student
- ✅ One-click PDF result card download
- ✅ Student search by name or roll number
- ✅ Responsive Bootstrap 5 UI

---

## Tech Stack
| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10+, Flask 3.0 |
| Database | SQLite via SQLAlchemy |
| Frontend | Bootstrap 5, Jinja2 |
| Auth | Flask-Login, Werkzeug |
| PDF | ReportLab |

---

## Grade Scale
| Percentage | Grade | GPA | Status |
|-----------|-------|-----|--------|
| 90–100% | A+ | 4.0 | Pass |
| 80–89% | A | 3.7 | Pass |
| 70–79% | B | 3.0 | Pass |
| 60–69% | C | 2.0 | Pass |
| 50–59% | D | 1.0 | Pass |
| Below 50% | F | 0.0 | Fail |

---

*Built for FYP Hub — fyp-hub.com*
