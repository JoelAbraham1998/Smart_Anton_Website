# Red Bin Platform™ — Product Website

> **Official Product Website:** Red Bin Platform™ (Scrap Accounting, Defect Containment & Pareto Analysis)  
> **Company:** NL Technologies Pvt. Ltd.  
> **Compliance Standards:** IATF 16949 : 2016, ISO 9001 : 2015, Six Sigma CAPA, 8D Problem Solving  
> **Tagline:** *"Zero Defect Escapes. Real-Time Shift Scrap Containment & Pareto Analytics."*

---

## 1. Quick Start

### 1.1 Local Development (Python 3.12+ & Django 5.x)
```bash
# Navigate to the project directory
cd "c:\NLTech\Red bin website"

# Apply SQLite database migrations
python manage.py migrate

# Collect static assets
python manage.py collectstatic --noinput

# Run development server on port 8000 (or 8050)
python manage.py runserver 8000
```
Open **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)** in your browser.

---

## 2. Project Architecture

```
Red bin website/
├── smart_anton_project/        # Django Core Project configuration
│   ├── settings.py            # Settings, WhiteNoise, Security & Apps
│   ├── urls.py                # Main project routing
│   ├── wsgi.py                # WSGI entrypoint for Gunicorn
│   └── asgi.py                # ASGI entrypoint
├── smart_anton_app/               # Application logic & View controllers
│   ├── admin.py               # Django Admin definitions
│   ├── apps.py                # RedBinAppConfig definition
│   ├── forms.py               # Contact and feedback form models
│   ├── models.py              # ContactMessage and database models
│   ├── urls.py                # App-level routing and URL patterns
│   ├── views.py               # Platform controllers and catalog
│   ├── integration_urls.py    # CRM synchronization endpoints
│   ├── integration_views.py   # REST API integration views
│   └── migrations/            # Database schema migrations
├── templates/                 # UI HTML templates
├── static/                    # CSS, JS, images, icons and manifest
├── manage.py                  # Django management CLI
├── Dockerfile                 # Container image specification
├── docker-compose.yml         # Containerized production stack
├── entrypoint.sh              # Container startup & SSL termination
└── requirements.txt           # Python dependency specifications
```
