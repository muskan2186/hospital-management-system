# MediCore — Hospital Management System
## Python Flask + SQLite + REST API

A full-stack Hospital Management System with a dark themed GUI, built with
Python (Flask), SQLAlchemy (SQLite), and vanilla JS.

---

## 📁 Project Structure

```
hms/
├── app.py            # Flask app + all REST API routes
├── models.py         # SQLAlchemy ORM models
├── database.py       # DB instance + seed data
├── requirements.txt  # Python dependencies
├── templates/
│   └── index.html    # Jinja2 HTML template
└── static/
    ├── css/style.css # Full UI stylesheet
    └── js/app.js     # Frontend JS (fetch API calls)
```

---

## 🚀 Setup & Run

### 1. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the server
```bash
python app.py
```

### 4. Open in browser
```
http://localhost:5000
```

The SQLite database (`medicore.db`) is auto-created and seeded with
sample data on first run.

---

## 🌐 REST API Reference

### Patients
| Method | Endpoint                  | Description         |
|--------|---------------------------|---------------------|
| GET    | `/api/patients`           | List / search       |
| POST   | `/api/patients`           | Register new        |
| GET    | `/api/patients/<id>`      | Get one             |
| PUT    | `/api/patients/<id>`      | Update              |
| DELETE | `/api/patients/<id>`      | Delete              |

### Doctors
| Method | Endpoint                  | Description         |
|--------|---------------------------|---------------------|
| GET    | `/api/doctors`            | List / search       |
| POST   | `/api/doctors`            | Add new             |
| DELETE | `/api/doctors/<id>`       | Remove              |

### Appointments
| Method | Endpoint                        | Description      |
|--------|---------------------------------|------------------|
| GET    | `/api/appointments`             | List / search    |
| POST   | `/api/appointments`             | Schedule new     |
| PUT    | `/api/appointments/<id>`        | Update status    |
| DELETE | `/api/appointments/<id>`        | Delete           |

### Pharmacy
| Method | Endpoint                        | Description      |
|--------|---------------------------------|------------------|
| GET    | `/api/pharmacy`                 | List / search    |
| POST   | `/api/pharmacy`                 | Add medicine     |
| PUT    | `/api/pharmacy/<id>/restock`    | Restock (+qty)   |
| DELETE | `/api/pharmacy/<id>`            | Remove           |

### Billing
| Method | Endpoint                        | Description      |
|--------|---------------------------------|------------------|
| GET    | `/api/billing`                  | List / search    |
| POST   | `/api/billing`                  | Generate bill    |
| PUT    | `/api/billing/<id>/pay`         | Mark as paid     |
| DELETE | `/api/billing/<id>`             | Delete           |

### Laboratory
| Method | Endpoint                        | Description      |
|--------|---------------------------------|------------------|
| GET    | `/api/lab`                      | List / search    |
| POST   | `/api/lab`                      | New order        |
| PUT    | `/api/lab/<id>/process`         | Start processing |
| PUT    | `/api/lab/<id>/complete`        | Record result    |
| DELETE | `/api/lab/<id>`                 | Delete           |

### Other
| Method | Endpoint            | Description              |
|--------|---------------------|--------------------------|
| GET    | `/api/dashboard`    | Dashboard stats + data   |
| GET    | `/api/wards`        | Ward & bed occupancy     |

---

## 📦 Tech Stack
- **Backend**: Python 3.10+, Flask 3.x, Flask-SQLAlchemy
- **Database**: SQLite (file: `medicore.db`) — swap to PostgreSQL/MySQL by changing `SQLALCHEMY_DATABASE_URI`
- **Frontend**: HTML5, CSS3 (CSS Variables, Grid, Flexbox), Vanilla JavaScript (fetch API)
- **Fonts**: DM Serif Display, DM Sans, JetBrains Mono (Google Fonts)

---

## 🔄 Switch to PostgreSQL
In `app.py`, replace:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///medicore.db'
```
with:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:password@localhost/medicore'
```
Then `pip install psycopg2-binary`.
