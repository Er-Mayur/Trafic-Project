# Traffic Fine System (Django + MySQL)

A role-based traffic fine web application with two roles:
- Admin: add, edit, delete fines and manage vehicle owners.
- User: login with vehicle number and DOB password, and view own fines.

## Tech Stack
- Python
- Django
- MySQL (with PyMySQL driver)
- Bootstrap 5

## Login Rules
- User username: Vehicle Registration Number (example: MH19EP9877)
- User password: Owner DOB in DDMMYYYY format

## Default Violation Types
- Lane/Line Breaking
- Red Light Jump
- Over Speeding
- Without Helmet
- No Seatbelt
- Wrong Parking
- Using Mobile While Driving
- Drunk Driving
- Driving Without Required Documents

## Setup
1. Install dependencies:
   pip install -r requirements.txt

2. Apply migrations:
   python manage.py migrate

3. Create admin user:
   python manage.py createsuperuser

4. Run server:
   python manage.py runserver

5. Open app:
   http://127.0.0.1:8000/

## MySQL Configuration
By default, project runs on SQLite for quick setup.
To switch to MySQL, export these environment variables:
- USE_MYSQL=1
- MYSQL_DATABASE
- MYSQL_USER
- MYSQL_PASSWORD
- MYSQL_HOST
- MYSQL_PORT

See .env.example for values.

## Main URLs
- Home: /
- User Login: /user/login/
- Admin Login: /admin/login/
- Django Admin: /django-admin/
