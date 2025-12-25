# FormPulse - Feedback Collection Platform

A modern SaaS platform for creating surveys and collecting feedback, built with Django and MySQL.

## Features

- User authentication (register, login, profile management)
- Create and manage surveys
- Multiple question types (text, rating, multiple choice, yes/no)
- Real-time analytics and response visualization
- Export responses to CSV/JSON
- Beautiful, responsive UI
- Multi-tenant architecture

## Tech Stack

- **Backend:** Django 5.0
- **Database:** MySQL 8.0
- **Frontend:** Django Templates + Tailwind CSS
- **Charts:** Chart.js

## Quick Start

### Prerequisites

- Python 3.10+
- MySQL 8.0+
- pip

### Installation

1. **Clone the repository**
```bash
cd formpulse
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Create MySQL database**
```sql
CREATE DATABASE CV_Saas_Platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'CV_Saas_User'@'localhost' IDENTIFIED BY 'CV_Saas@123';
GRANT ALL PRIVILEGES ON CV_Saas_Platform.* TO 'CV_Saas_User'@'localhost';
FLUSH PRIVILEGES;
```

5. **Run migrations**
```bash
python manage.py makemigrations accounts
python manage.py makemigrations surveys
python manage.py migrate
```

6. **Create superuser (optional)**
```bash
python manage.py createsuperuser
```

7. **Run development server**
```bash
python manage.py runserver
```

8. **Visit the application**
```
http://127.0.0.1:8000
```

## Project Structure

```
formpulse/
├── formpulse/          # Project configuration
├── accounts/           # User authentication app
├── surveys/            # Survey management app
├── templates/          # Global templates
├── static/             # Static files (CSS, JS)
├── manage.py
├── requirements.txt
└── .env               # Environment variables
```

## API Endpoints

### Authentication
- `GET /accounts/login/` - Login page
- `GET /accounts/register/` - Registration page
- `GET /accounts/logout/` - Logout
- `GET /accounts/profile/` - User profile

### Surveys
- `GET /dashboard/` - User dashboard
- `GET /surveys/new/` - Create survey
- `GET /surveys/<id>/` - Survey detail
- `GET /surveys/<id>/edit/` - Edit survey
- `GET /surveys/<id>/responses/` - View responses

### Public
- `GET /s/<slug>/` - Public survey form
- `GET /s/<slug>/thanks/` - Thank you page

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| SECRET_KEY | Django secret key | - |
| DEBUG | Debug mode | True |
| DB_NAME | Database name | CV_Saas_Platform |
| DB_USER | Database user | CV_Saas_User |
| DB_PASSWORD | Database password | CV_Saas@123 |
| DB_HOST | Database host | localhost |
| DB_PORT | Database port | 3306 |

## License

This project is for educational purposes.
