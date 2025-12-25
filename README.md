# FormPulse 📊

A modern SaaS platform for creating and managing feedback surveys with multi-tenant architecture and subscription-based pricing.

## 🎯 Overview

FormPulse is a feedback collection platform that enables businesses to create custom surveys, collect responses, and analyze feedback data. Built with Django and MySQL, it features a clean interface and powerful backend architecture.

## ✨ Key Features

- **Multi-Tenant SaaS Architecture** - Isolated user data with secure authentication
- **Tiered Subscription Plans** - FREE, PRO, and ENTERPRISE with different limits
- **Survey Management** - Create, edit, publish, and manage surveys
- **Multiple Question Types** - Text, textarea, rating, multiple choice, yes/no, email, number
- **Public Survey Links** - Share surveys via unique URLs
- **Response Analytics** - View and analyze survey responses
- **Custom Branding** - Personalize surveys with company colors and branding
- **Data Export** - Export responses to CSV and JSON formats
- **User Profiles** - Manage account settings and view statistics
- **Responsive Design** - Works on desktop and mobile devices

## 🛠️ Tech Stack

- **Backend:** Django 5.0.1, Python 3.13
- **Database:** MySQL 8.0
- **Frontend:** HTML, CSS, JavaScript
- **Authentication:** Django Auth with custom User model
- **Deployment Ready:** Configured for PythonAnywhere

## 📦 Installation

1. Clone the repository
2. Create virtual environment: `python -m venv venv`
3. Activate venv: `.\venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Linux/Mac)
4. Install dependencies: `pip install -r requirements.txt`
5. Create `.env` file with database credentials
6. Run migrations: `python manage.py migrate`
7. Create superuser: `python manage.py createsuperuser`
8. Start server: `python manage.py runserver`

## 🎮 Demo Users

- **Admin:** admin@example.com / admin@123
- **Free Plan:** john@example.com / test123
- **Pro Plan:** sarah@example.com / test123
- **Enterprise:** mike@example.com / test123

## 📈 Subscription Plans

| Plan | Surveys | Responses per Survey |
|------|---------|---------------------|
| FREE | 3 | 100 |
| PRO | 50 | 1,000 |
| ENTERPRISE | 999 | Unlimited |

## 🚀 Future Enhancements

- Payment integration (Stripe)
- Email notifications
- Advanced analytics with charts
- Team collaboration features
- API & webhooks
- Survey templates

## 📝 License

MIT License

## 👨‍💻 Author

Sanjay B G