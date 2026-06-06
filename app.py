"""
Luxury Salon & Spa Management System
-------------------------------------
Run:
    1. Import salon.sql into MySQL:  mysql -u root -p < salon.sql
    2. pip install -r requirements.txt
    3. python app.py
    4. Open http://127.0.0.1:5000

Default admin login -> username: admin , password: admin123
"""

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify
)
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime, date

app = Flask(__name__)
app.secret_key = "luxury-salon-secret-key-change-me"

# ---------------- MySQL Config ----------------
app.config['MYSQL_HOST']     = 'localhost'
app.config['MYSQL_USER']     = 'root'
app.config['MYSQL_PASSWORD'] = 'pranjali@080306'           # <-- set your MySQL root password
app.config['MYSQL_DB'] = 'salon'
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)


# ---------------- Helpers ----------------
def login_required(f):
    @wraps(f)
    def wrap(*a, **kw):
        if 'user_id' not in session:
            flash('Please login to continue.', 'warning')
            return redirect(url_for('login'))
        return f(*a, **kw)
    return wrap


def admin_required(f):
    @wraps(f)
    def wrap(*a, **kw):
        if 'admin_id' not in session:
            flash('Admin login required.', 'warning')
            return redirect(url_for('admin_login'))
        return f(*a, **kw)
    return wrap


@app.context_processor
def inject_globals():
    site = {'site_name': 'Luxury Salon & Spa'}
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM settings LIMIT 1")
        row = cur.fetchone()
        cur.close()
        if row:
            site = row
    except Exception:
        pass
    return {'site': site, 'current_year': datetime.now().year}


# =============================================================
# PUBLIC PAGES
# =============================================================
@app.route('/')
def index():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM services WHERE is_active=1 LIMIT 6")
    services = cur.fetchall()
    cur.execute("SELECT * FROM reviews WHERE is_visible=1 ORDER BY id DESC LIMIT 6")
    reviews = cur.fetchall()
    cur.close()
    return render_template('index.html', services=services, reviews=reviews)


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/services')
def services():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM services WHERE is_active=1")
    items = cur.fetchall()
    cur.close()
    return render_template('services.html', services=items)


@app.route('/stylists')
def stylists():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM staff WHERE is_available=1")
    team = cur.fetchall()
    cur.close()
    return render_template('about.html', team=team, only_team=True)


@app.route('/gallery')
def gallery():
    return render_template('gallery.html')


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        flash('Thanks! We will get back to you shortly.', 'success')
        return redirect(url_for('contact'))
    return render_template('contact.html')


@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        name    = request.form.get('name', '').strip()
        rating  = int(request.form.get('rating', 5))
        message = request.form.get('message', '').strip()
        uid     = session.get('user_id')
        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO reviews(user_id, name, rating, message) VALUES(%s,%s,%s,%s)",
            (uid, name, rating, message)
        )
        mysql.connection.commit()
        cur.close()
        flash('Thank you for your feedback!', 'success')
        return redirect(url_for('feedback'))
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM reviews WHERE is_visible=1 ORDER BY id DESC")
    reviews = cur.fetchall()
    cur.close()
    return render_template('feedback.html', reviews=reviews)


# =============================================================
# AUTH (Users)
# =============================================================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name     = request.form['name'].strip()
        email    = request.form['email'].strip().lower()
        phone    = request.form.get('phone', '').strip()
        password = request.form['password']

        if not (name and email and password):
            flash('All fields are required.', 'danger')
            return redirect(url_for('register'))

        hashed = generate_password_hash(password)
        cur = mysql.connection.cursor()
        cur.execute("SELECT id FROM users WHERE email=%s", (email,))
        if cur.fetchone():
            cur.close()
            flash('Email already registered. Please login.', 'warning')
            return redirect(url_for('login'))

        cur.execute(
            "INSERT INTO users(name,email,phone,password) VALUES(%s,%s,%s,%s)",
            (name, email, phone, hashed)
        )
        mysql.connection.commit()
        cur.close()
        flash('Account created! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form['email'].strip().lower()
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()
        cur.close()
        if user and check_password_hash(user['password'], password):
            session['user_id']   = user['id']
            session['user_name'] = user['name']
            flash(f"Welcome back, {user['name']}!", 'success')
            return redirect(url_for('profile'))
        flash('Invalid email or password.', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('user_name', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


# =============================================================
# USER DASHBOARD
# =============================================================
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    cur = mysql.connection.cursor()
    if request.method == 'POST':
        name    = request.form['name']
        phone   = request.form.get('phone', '')
        address = request.form.get('address', '')
        cur.execute(
            "UPDATE users SET name=%s, phone=%s, address=%s WHERE id=%s",
            (name, phone, address, session['user_id'])
        )
        mysql.connection.commit()
        session['user_name'] = name
        flash('Profile updated.', 'success')

    cur.execute("SELECT * FROM users WHERE id=%s", (session['user_id'],))
    user = cur.fetchone()

    cur.execute("""
        SELECT b.*, s.name AS service_name, st.name AS staff_name
        FROM bookings b
        LEFT JOIN services s ON s.id=b.service_id
        LEFT JOIN staff    st ON st.id=b.staff_id
        WHERE b.user_id=%s AND b.booking_date >= CURDATE()
        ORDER BY b.booking_date ASC LIMIT 5
    """, (session['user_id'],))
    upcoming = cur.fetchall()
    cur.close()
    return render_template('profile.html', user=user, upcoming=upcoming)


@app.route('/my-bookings')
@login_required
def my_bookings():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT b.*, s.name AS service_name, s.price, st.name AS staff_name,
               p.status AS payment_status
        FROM bookings b
        LEFT JOIN services s ON s.id=b.service_id
        LEFT JOIN staff    st ON st.id=b.staff_id
        LEFT JOIN payments p  ON p.booking_id=b.id
        WHERE b.user_id=%s
        ORDER BY b.created_at DESC
    """, (session['user_id'],))
    bookings = cur.fetchall()
    cur.close()
    return render_template('my_bookings.html', bookings=bookings)


@app.route('/cancel-booking/<int:bid>')
@login_required
def cancel_booking(bid):
    cur = mysql.connection.cursor()
    cur.execute(
        "UPDATE bookings SET status='Cancelled' WHERE id=%s AND user_id=%s",
        (bid, session['user_id'])
    )
    mysql.connection.commit()
    cur.close()
    flash('Booking cancelled.', 'info')
    return redirect(url_for('my_bookings'))


# =============================================================
# BOOKING
# =============================================================
@app.route('/booking', methods=['GET', 'POST'])
def booking():
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, name, price FROM services WHERE is_active=1")
    services = cur.fetchall()
    cur.execute("SELECT id, name, specialization FROM staff WHERE is_available=1")
    team = cur.fetchall()

    if request.method == 'POST':
        full_name = request.form['full_name']
        email     = request.form['email']
        phone     = request.form['phone']
        sid       = request.form.get('service_id') or None
        stid      = request.form.get('staff_id')   or None
        bdate     = request.form['booking_date']
        btime     = request.form['booking_time']
        notes     = request.form.get('notes', '')
        uid       = session.get('user_id')

        cur.execute("""
            INSERT INTO bookings
            (user_id, full_name, email, phone, service_id, staff_id,
             booking_date, booking_time, notes)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (uid, full_name, email, phone, sid, stid, bdate, btime, notes))
        booking_id = cur.lastrowid

        # create pending payment record
        if sid:
            cur.execute("SELECT price FROM services WHERE id=%s", (sid,))
            row = cur.fetchone()
            if row:
                cur.execute(
                    "INSERT INTO payments(booking_id, amount, status) VALUES(%s,%s,'Pending')",
                    (booking_id, row['price'])
                )
        mysql.connection.commit()
        cur.close()
        flash('Your appointment has been booked! We will confirm shortly.', 'success')
        return redirect(url_for('my_bookings') if uid else url_for('index'))

    cur.close()
    return render_template('booking.html', services=services, team=team)


# =============================================================
# ADMIN AUTH
# =============================================================
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        u = request.form['username'].strip()
        p = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM admins WHERE username=%s", (u,))
        admin = cur.fetchone()
        cur.close()
        # passwords stored as plain in seed for easy first-time login;
        # also support hashed values if you change them later.
        ok = False
        if admin:
            if admin['password'] == p:
                ok = True
            else:
                try:
                    ok = check_password_hash(admin['password'], p)
                except Exception:
                    ok = False
        if ok:
            session['admin_id'] = admin['id']
            session['admin_username'] = admin['username']
            flash('Welcome, Admin!', 'success')
            return redirect(url_for('admin_dashboard'))
        flash('Invalid admin credentials.', 'danger')
    return render_template('admin/admin_login.html')


@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_id', None)
    session.pop('admin_username', None)
    return redirect(url_for('admin_login'))


# =============================================================
# ADMIN DASHBOARD
# =============================================================
@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    cur = mysql.connection.cursor()
    cur.execute("SELECT COUNT(*) c FROM users");      total_customers = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) c FROM bookings WHERE booking_date=CURDATE()")
    today_bookings = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) c FROM staff");      staff_count     = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) c FROM bookings WHERE status='Pending'")
    pending = cur.fetchone()['c']
    cur.execute("""
        SELECT COALESCE(SUM(amount),0) s FROM payments
        WHERE status='Paid' AND MONTH(paid_at)=MONTH(CURDATE())
    """)
    monthly_revenue = cur.fetchone()['s'] or 0

    # last 7 days bookings (for chart)
    cur.execute("""
        SELECT DATE(booking_date) d, COUNT(*) c
        FROM bookings
        WHERE booking_date >= DATE_SUB(CURDATE(), INTERVAL 6 DAY)
        GROUP BY DATE(booking_date)
        ORDER BY d
    """)
    chart_rows = cur.fetchall()

    cur.execute("""
        SELECT b.*, s.name AS service_name, u.name AS customer
        FROM bookings b
        LEFT JOIN services s ON s.id=b.service_id
        LEFT JOIN users    u ON u.id=b.user_id
        ORDER BY b.created_at DESC LIMIT 6
    """)
    recent = cur.fetchall()
    cur.close()

    chart_labels = [r['d'].strftime('%d %b') for r in chart_rows]
    chart_data   = [r['c'] for r in chart_rows]

    return render_template('admin/dashboard.html',
        total_customers=total_customers,
        today_bookings=today_bookings,
        staff_count=staff_count,
        pending=pending,
        monthly_revenue=monthly_revenue,
        chart_labels=chart_labels,
        chart_data=chart_data,
        recent=recent
    )


# ----------- Customers -----------
@app.route('/admin/users')
@admin_required
def admin_users():
    q = request.args.get('q', '').strip()
    cur = mysql.connection.cursor()
    if q:
        like = f"%{q}%"
        cur.execute("SELECT * FROM users WHERE name LIKE %s OR email LIKE %s ORDER BY id DESC",
                    (like, like))
    else:
        cur.execute("SELECT * FROM users ORDER BY id DESC")
    users = cur.fetchall()
    cur.close()
    return render_template('admin/manage_users.html', users=users, q=q)


@app.route('/admin/users/delete/<int:uid>')
@admin_required
def admin_delete_user(uid):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM users WHERE id=%s", (uid,))
    mysql.connection.commit()
    cur.close()
    flash('User deleted.', 'info')
    return redirect(url_for('admin_users'))


# ----------- Bookings -----------
@app.route('/admin/bookings')
@admin_required
def admin_bookings():
    """Active / upcoming bookings (today + future)."""
    view   = request.args.get('view', 'all')          # all | today | upcoming
    status = request.args.get('status', '').strip()
    q      = request.args.get('q', '').strip()

    sql = """
        SELECT b.*, s.name AS service_name, s.price AS service_price,
               s.duration_min, st.name AS staff_name, u.name AS customer,
               p.status AS payment_status, p.amount AS payment_amount
        FROM bookings b
        LEFT JOIN services s ON s.id=b.service_id
        LEFT JOIN staff    st ON st.id=b.staff_id
        LEFT JOIN users    u  ON u.id=b.user_id
        LEFT JOIN payments p  ON p.booking_id=b.id
        WHERE b.booking_date >= CURDATE()
    """
    params = []
    if view == 'today':
        sql += " AND b.booking_date = CURDATE()"
    if status:
        sql += " AND b.status=%s"
        params.append(status)
    if q:
        sql += " AND (b.full_name LIKE %s OR b.email LIKE %s OR b.phone LIKE %s)"
        like = f"%{q}%"
        params += [like, like, like]
    sql += " ORDER BY b.booking_date ASC, b.booking_time ASC"

    cur = mysql.connection.cursor()
    cur.execute(sql, tuple(params))
    bookings = cur.fetchall()

    # quick stats for the top cards
    cur.execute("SELECT COUNT(*) c FROM bookings WHERE booking_date=CURDATE()")
    today_count = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) c FROM bookings WHERE booking_date>CURDATE()")
    upcoming_count = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) c FROM bookings WHERE status='Pending'")
    pending_count = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) c FROM bookings WHERE booking_date<CURDATE()")
    past_count = cur.fetchone()['c']
    cur.close()

    return render_template('admin/manage_bookings.html',
        bookings=bookings, view=view, status=status, q=q,
        today_count=today_count, upcoming_count=upcoming_count,
        pending_count=pending_count, past_count=past_count)


@app.route('/admin/bookings/past')
@admin_required
def admin_past_bookings():
    """History — bookings before today, OR Completed / Cancelled / Rejected."""
    status = request.args.get('status', '').strip()
    q      = request.args.get('q', '').strip()
    month  = request.args.get('month', '').strip()      # format YYYY-MM

    sql = """
        SELECT b.*, s.name AS service_name, s.price AS service_price,
               st.name AS staff_name, u.name AS customer,
               p.status AS payment_status, p.amount AS payment_amount
        FROM bookings b
        LEFT JOIN services s ON s.id=b.service_id
        LEFT JOIN staff    st ON st.id=b.staff_id
        LEFT JOIN users    u  ON u.id=b.user_id
        LEFT JOIN payments p  ON p.booking_id=b.id
        WHERE (b.booking_date < CURDATE()
               OR b.status IN ('Completed','Cancelled','Rejected'))
    """
    params = []
    if status:
        sql += " AND b.status=%s"
        params.append(status)
    if q:
        sql += " AND (b.full_name LIKE %s OR b.email LIKE %s OR b.phone LIKE %s)"
        like = f"%{q}%"
        params += [like, like, like]
    if month:
        sql += " AND DATE_FORMAT(b.booking_date,'%%Y-%%m')=%s"
        params.append(month)
    sql += " ORDER BY b.booking_date DESC, b.booking_time DESC"

    cur = mysql.connection.cursor()
    cur.execute(sql, tuple(params))
    bookings = cur.fetchall()

    # summary stats for past
    cur.execute("""
        SELECT
          COUNT(*) total,
          SUM(status='Completed') completed,
          SUM(status='Cancelled') cancelled,
          SUM(status='Rejected')  rejected
        FROM bookings
        WHERE booking_date < CURDATE()
           OR status IN ('Completed','Cancelled','Rejected')
    """)
    stats = cur.fetchone()
    cur.execute("""
        SELECT COALESCE(SUM(p.amount),0) earned
        FROM payments p JOIN bookings b ON b.id=p.booking_id
        WHERE p.status='Paid'
          AND (b.booking_date < CURDATE() OR b.status='Completed')
    """)
    earned = cur.fetchone()['earned'] or 0
    cur.close()

    return render_template('admin/past_bookings.html',
        bookings=bookings, status=status, q=q, month=month,
        stats=stats, earned=earned)


@app.route('/admin/bookings/<int:bid>')
@admin_required
def admin_booking_detail(bid):
    """Full single-appointment view with everything."""
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT b.*, s.name AS service_name, s.category, s.price AS service_price,
               s.duration_min, s.description AS service_desc,
               st.name AS staff_name, st.specialization, st.image AS staff_image,
               u.name AS customer, u.email AS customer_email, u.phone AS customer_phone,
               u.address AS customer_address,
               p.status AS payment_status, p.amount AS payment_amount,
               p.method AS payment_method, p.paid_at
        FROM bookings b
        LEFT JOIN services s ON s.id=b.service_id
        LEFT JOIN staff    st ON st.id=b.staff_id
        LEFT JOIN users    u  ON u.id=b.user_id
        LEFT JOIN payments p  ON p.booking_id=b.id
        WHERE b.id=%s
    """, (bid,))
    bk = cur.fetchone()
    cur.close()
    if not bk:
        flash('Booking not found.', 'danger')
        return redirect(url_for('admin_bookings'))
    return render_template('admin/booking_detail.html', b=bk)


@app.route('/admin/bookings/status/<int:bid>/<string:status>')
@admin_required
def admin_update_booking(bid, status):
    if status not in ('Pending', 'Accepted', 'Rejected', 'Completed', 'Cancelled'):
        flash('Invalid status.', 'danger')
        return redirect(url_for('admin_bookings'))
    cur = mysql.connection.cursor()
    cur.execute("UPDATE bookings SET status=%s WHERE id=%s", (status, bid))
    mysql.connection.commit()
    cur.close()
    flash(f'Booking marked as {status}.', 'success')
    return redirect(url_for('admin_bookings'))


# ----------- Services -----------
@app.route('/admin/services', methods=['GET', 'POST'])
@admin_required
def admin_services():
    cur = mysql.connection.cursor()
    if request.method == 'POST':
        name     = request.form['name']
        category = request.form.get('category', '')
        desc     = request.form.get('description', '')
        price    = request.form['price']
        duration = request.form.get('duration_min', 60)
        image    = request.form.get('image', '')
        cur.execute("""INSERT INTO services(name,category,description,price,duration_min,image)
                       VALUES(%s,%s,%s,%s,%s,%s)""",
                    (name, category, desc, price, duration, image))
        mysql.connection.commit()
        flash('Service added.', 'success')
        return redirect(url_for('admin_services'))

    cur.execute("SELECT * FROM services ORDER BY id DESC")
    items = cur.fetchall()
    cur.close()
    return render_template('admin/manage_services.html', services=items)


@app.route('/admin/services/edit/<int:sid>', methods=['POST'])
@admin_required
def admin_edit_service(sid):
    cur = mysql.connection.cursor()
    cur.execute("""UPDATE services SET name=%s, category=%s, description=%s,
                   price=%s, duration_min=%s, image=%s WHERE id=%s""",
                (request.form['name'], request.form.get('category', ''),
                 request.form.get('description', ''), request.form['price'],
                 request.form.get('duration_min', 60),
                 request.form.get('image', ''), sid))
    mysql.connection.commit()
    cur.close()
    flash('Service updated.', 'success')
    return redirect(url_for('admin_services'))


@app.route('/admin/services/delete/<int:sid>')
@admin_required
def admin_delete_service(sid):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM services WHERE id=%s", (sid,))
    mysql.connection.commit()
    cur.close()
    flash('Service deleted.', 'info')
    return redirect(url_for('admin_services'))


# ----------- Staff -----------
@app.route('/admin/staff', methods=['GET', 'POST'])
@admin_required
def admin_staff():
    cur = mysql.connection.cursor()
    if request.method == 'POST':
        cur.execute("""INSERT INTO staff(name,specialization,experience_years,
                       rating,bio,image,working_hours)
                       VALUES(%s,%s,%s,%s,%s,%s,%s)""",
                    (request.form['name'], request.form.get('specialization', ''),
                     request.form.get('experience_years', 0),
                     request.form.get('rating', 5.0),
                     request.form.get('bio', ''),
                     request.form.get('image', ''),
                     request.form.get('working_hours', '10:00 - 19:00')))
        mysql.connection.commit()
        flash('Stylist added.', 'success')
        return redirect(url_for('admin_staff'))

    cur.execute("SELECT * FROM staff ORDER BY id DESC")
    team = cur.fetchall()
    cur.close()
    return render_template('admin/manage_staff.html', team=team)


@app.route('/admin/staff/delete/<int:stid>')
@admin_required
def admin_delete_staff(stid):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM staff WHERE id=%s", (stid,))
    mysql.connection.commit()
    cur.close()
    flash('Stylist removed.', 'info')
    return redirect(url_for('admin_staff'))


# ----------- Payments -----------
@app.route('/admin/payments')
@admin_required
def admin_payments():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT p.*, b.full_name, b.booking_date, s.name AS service_name
        FROM payments p
        LEFT JOIN bookings b ON b.id=p.booking_id
        LEFT JOIN services s ON s.id=b.service_id
        ORDER BY p.id DESC
    """)
    payments = cur.fetchall()
    cur.close()
    return render_template('admin/payments.html', payments=payments)


@app.route('/admin/payments/mark/<int:pid>/<string:status>')
@admin_required
def admin_mark_payment(pid, status):
    if status not in ('Pending', 'Paid', 'Refunded'):
        return redirect(url_for('admin_payments'))
    cur = mysql.connection.cursor()
    cur.execute("UPDATE payments SET status=%s WHERE id=%s", (status, pid))
    mysql.connection.commit()
    cur.close()
    flash(f'Payment marked as {status}.', 'success')
    return redirect(url_for('admin_payments'))


# ----------- Reviews -----------
@app.route('/admin/feedbacks')
@admin_required
def admin_feedbacks():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM reviews ORDER BY id DESC")
    reviews = cur.fetchall()
    cur.close()
    return render_template('admin/feedbacks.html', reviews=reviews)


@app.route('/admin/feedbacks/toggle/<int:rid>')
@admin_required
def admin_toggle_review(rid):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE reviews SET is_visible = 1 - is_visible WHERE id=%s", (rid,))
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('admin_feedbacks'))


@app.route('/admin/feedbacks/delete/<int:rid>')
@admin_required
def admin_delete_review(rid):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM reviews WHERE id=%s", (rid,))
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('admin_feedbacks'))


# ----------- Reports -----------
@app.route('/admin/reports')
@admin_required
def admin_reports():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT DATE(booking_date) d, COUNT(*) c
        FROM bookings
        WHERE booking_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
        GROUP BY DATE(booking_date) ORDER BY d
    """)
    daily = cur.fetchall()
    cur.execute("""
        SELECT DATE_FORMAT(paid_at, '%%Y-%%m') m, COALESCE(SUM(amount),0) total
        FROM payments WHERE status='Paid'
        GROUP BY DATE_FORMAT(paid_at, '%%Y-%%m') ORDER BY m
    """)
    monthly = cur.fetchall()
    cur.close()

    daily_labels   = [r['d'].strftime('%d %b') for r in daily]
    daily_data     = [r['c'] for r in daily]
    monthly_labels = [r['m'] for r in monthly]
    monthly_data   = [float(r['total']) for r in monthly]

    return render_template('admin/reports.html',
        daily_labels=daily_labels, daily_data=daily_data,
        monthly_labels=monthly_labels, monthly_data=monthly_data)


# ----------- Settings -----------
@app.route('/admin/settings', methods=['GET', 'POST'])
@admin_required
def admin_settings():
    cur = mysql.connection.cursor()
    if request.method == 'POST':
        cur.execute("""UPDATE settings SET site_name=%s, logo=%s, email=%s,
                       phone=%s, address=%s, opening_hours=%s, theme=%s
                       WHERE id=1""",
                    (request.form['site_name'], request.form.get('logo', 'logo.png'),
                     request.form['email'], request.form['phone'],
                     request.form.get('address', ''),
                     request.form['opening_hours'],
                     request.form.get('theme', 'gold-dark')))
        mysql.connection.commit()
        flash('Settings saved.', 'success')
        return redirect(url_for('admin_settings'))

    cur.execute("SELECT * FROM settings LIMIT 1")
    s = cur.fetchone()
    cur.close()
    return render_template('admin/settings.html', s=s)


# =============================================================
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
