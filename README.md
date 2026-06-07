
# Luxury Salon & Spa Management System

Premium full-stack salon website built with **Python (Flask) + MySQL + HTML/CSS/JS**.

## Folder Structure

```
salon_project/
│── app.py
│── requirements.txt
│── salon.sql
│── README.md
│── static/
│   │── css/
│   │    ├── style.css
│   │    └── admin.css
│   │── js/
│   │    ├── script.js
│   │    └── booking.js
│   │── images/        (drop your logo.png / banner.jpg here)
│── templates/
│   │── base.html
│   │── index.html
│   │── about.html
│   │── services.html
│   │── booking.html
│   │── login.html
│   │── register.html
│   │── profile.html
│   │── my_bookings.html
│   │── contact.html
│   │── gallery.html
│   │── feedback.html
│   │── admin/
│        ├── admin_base.html
│        ├── admin_login.html
│        ├── dashboard.html
│        ├── manage_users.html
│        ├── manage_bookings.html
│        ├── manage_services.html
│        ├── manage_staff.html
│        ├── payments.html
│        ├── reports.html
│        ├── feedbacks.html
│        └── settings.html
```

## Setup (Local)

### 1. Install MySQL and create the database

```bash
mysql -u root -p < salon.sql
```

This creates the `salon_db` database with all tables and seed data.

### 2. Install Python dependencies

```bash
cd salon_project
pip install -r requirements.txt
```

> If `mysqlclient` fails on Windows, install via:
> `pip install mysqlclient` (need Microsoft C++ Build Tools), or use `pip install pymysql` and add `import pymysql; pymysql.install_as_MySQLdb()` at top of `app.py`.

### 3. Configure DB password

Open `app.py` and update:

```python
app.config['MYSQL_PASSWORD'] = 'your-mysql-password'
```

### 4. Run

```bash
python app.py
```

Open: **http://127.0.0.1:5000**

## Default Logins

| Role  | URL                           | Username/Email | Password   |
|-------|-------------------------------|----------------|------------|
| Admin | http://127.0.0.1:5000/admin   | `admin`        | `admin123` |
| User  | Register from /register page  | -              | -          |

## Features

### User Site
- Premium hero, navbar, footer
- Services catalogue with categories
- Stylist profiles
- Online appointment booking with date/time picker
- User registration / login
- Profile & booking history
- Cancel booking
- Contact form, feedback form, gallery

### Admin Dashboard (Dark Premium UI)
- Stats: customers, today's bookings, monthly revenue, staff, pending
- Bookings chart (Chart.js)
- Customer management (search + delete)
- Booking workflow (Accept / Reject / Complete)
- Services CRUD
- Staff CRUD
- Payments tracking (Pending / Paid / Refunded)
- Reviews moderation
- Reports with daily & monthly charts (printable)
- Site settings (name, phone, email, address, theme)

## Tech

- **Backend:** Flask 3, Flask-MySQLdb
- **Database:** MySQL 8
- **Frontend:** HTML5, CSS3 (custom premium theme), Vanilla JS
- **Charts:** Chart.js (CDN)
- **Icons:** Font Awesome 6 (CDN)
- **Fonts:** Playfair Display + Poppins (Google Fonts)

