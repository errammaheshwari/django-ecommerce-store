# Form & Field

A responsive Django e-commerce demonstration with SQLite, HTML, CSS and JavaScript.

## Features

- Product catalog, search, categories and detail pages
- Shopping cart, registration, sign-in and profile editing
- Checkout, stock checks and private order history
- Staff dashboard with sales charts and Django admin
- Lifestyle photographs with credits in the application
- Indian rupee pricing

## Setup

Install Python 3.12 or later, then open this folder in VS Code.

On Windows, run these commands in the integrated terminal.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_store
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000/ in a browser. You can also use the VS Code Django launch configuration after creating the environment.

Create an administrator with `.\.venv\Scripts\python.exe manage.py createsuperuser`. Visit /admin/ to manage products and /insights/ for the staff dashboard.

## Tests

```powershell
.\.venv\Scripts\python.exe manage.py test
```

## Notes

This is a local demonstration. Checkout records orders without collecting payments. Photographs are illustrative and may differ from the fictional catalog products. See /photo-credits/ for sources and licenses.

Before public deployment, set a strong DJANGO_SECRET_KEY, disable DEBUG, configure allowed hosts and HTTPS, and review Django's deployment checklist. The database contains private user and order information and should remain outside version control.
