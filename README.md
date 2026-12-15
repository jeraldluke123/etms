# Employee Training Management System (ETMS)

A full-stack Django web application for managing employee training: programs, trainers, enrolments,
sessions, attendance, learning materials, assessment scores, certificates, feedback and reports.

**Stack:** Python 3, Django, HTML, CSS (Bootstrap 5), Chart.js, SQLite.

## Roles
| Role | What they can do |
|------|------------------|
| **Admin (HR)** | Manage employees/trainers and departments, create/edit/delete programs, assign employees, see all reports and feedback |
| **Trainer** | See own programs, schedule sessions, mark attendance, upload materials, evaluate employees (score/status) |
| **Employee** | Register, browse and enrol in programs, view materials, track progress, give feedback, view/print certificates |

Access is enforced on the server (`accounts/decorators.py::role_required`, ownership checks in `training/views.py`).
Typing a restricted URL directly shows an **Access denied (403)** page, or redirects to login if signed out.

## Setup (Windows / macOS / Linux)
```bash
python -m venv venv
venv\Scripts\activate          # Windows      (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo     # optional demo data
python manage.py runserver
```
Open http://127.0.0.1:8000/

A ready-made `db.sqlite3` with demo data is included, so you can also just run `python manage.py runserver`.

## Demo logins (password for all: `Demo@12345`)
| Username | Role |
|----------|------|
| `admin` | Admin (HR) – also works at `/admin/` |
| `david`, `meera` | Trainer |
| `john`, `priya`, `peter`, `anita`, `ravi`, `sara` | Employee |

## Key features / exam requirement mapping
| Requirement | Where |
|-------------|-------|
| Home page + navigation | role-based dashboards (`training/views.py::dashboard`), `templates/base.html` |
| ≥ 2 apps, URL routing | `accounts` (users, departments), `training` (everything else) |
| Registration / login / logout | `accounts/views.py::register`, Django `LoginView`/`LogoutView` |
| Roles & access control | `User.role`, `role_required`, `check_manage` |
| ≥ 2 related models | `Department`, `User`, `Program`, `Enrollment`, `Session`, `Attendance`, `Material`, `Feedback` |
| Forms + validation | `accounts/forms.py`, `training/forms.py` (date checks, capacity, duplicate enrolment, score 0-100) |
| CRUD | Employees, Departments, Programs, Enrolments, Sessions, Materials |
| Template inheritance | every page extends `base.html`; reusable `form.html`, `confirm_delete.html` |
| Search & filter | employees (name/dept/role), programs (text/category/status/mode), enrolments (text/status) |
| Certificates | auto-eligible when status = Completed and score ≥ 40; printable page; public ID check at `/verify/` |

## Project structure
```
config/      settings, root urls, wsgi
accounts/    custom User (role), Department, auth views, employee & department CRUD
training/    Program, Enrollment, Session, Attendance, Material, Feedback, dashboard, certificates
templates/   base.html + page templates     static/css/style.css     media/  uploaded materials
```

## Deployment (PythonAnywhere example)
1. Upload the project / clone from GitHub, create a virtualenv and `pip install -r requirements.txt`.
2. Set environment variables: `SECRET_KEY=<random>`, `DEBUG=False`, `ALLOWED_HOSTS=<yourname>.pythonanywhere.com`,
   `CSRF_TRUSTED_ORIGINS=https://<yourname>.pythonanywhere.com`.
3. `python manage.py migrate`, `python manage.py seed_demo`, `python manage.py collectstatic`.
4. In the Web tab point WSGI to `config.wsgi`, map `/static/` to `staticfiles/` and `/media/` to `media/`.
(Render/Railway also work: start command `gunicorn config.wsgi`, build command `pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput`.)
Do not commit real secrets; the demo password is for local testing only. Change it before any public use.

## Individual modification note (fill in during the exam)
Describe the change you were asked to make, the files you edited and how you tested it.
