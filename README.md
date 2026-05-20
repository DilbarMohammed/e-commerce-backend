# AuroraCart Django Backend

Standalone Django REST Framework backend for the AuroraCart eCommerce platform.

## Tech

- Python
- Django
- Django REST Framework
- PostgreSQL
- JWT authentication
- Razorpay payment integration

## Setup

```powershell
cd "C:\Users\User\Desktop\Internship\E commerce\django-backend-only"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Update `.env` with your PostgreSQL password:

```env
DATABASE_URL=postgres://postgres:YOUR_PASSWORD@localhost:5432/auroracart_backend
```

Create the database in pgAdmin or psql:

```sql
CREATE DATABASE auroracart_backend;
```

Run:

```powershell
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

API:

```text
http://127.0.0.1:8000/api/
```

Admin:

```text
http://127.0.0.1:8000/admin/
```

