from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import csv
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'super_secret_car_key'

DB_FILE = 'database.db'
CSV_FILE = 'sales_data.csv'

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if not os.path.exists(DB_FILE):
        conn = get_db_connection()
        with open('database.sql', 'r') as f:
            conn.executescript(f.read())
        conn.commit()
        conn.close()

def init_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode='w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['user', 'car', 'color', 'battery', 'autopilot', 'total_price', 'date'])

@app.route('/')
def login():
    if 'user_id' in session:
        return redirect(url_for('cars'))
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def do_login():
    username = request.form['username']
    password = request.form['password']
    try:
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password)).fetchone()
        conn.close()
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('cars'))
        else:
            flash("Invalid username or password", "error")
            return redirect(url_for('login'))
    except sqlite3.Error as err:
        flash(f"Database Error: {err}", "error")
        return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        try:
            conn = get_db_connection()
            conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            flash("Registration successful. Please login.", "success")
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash("Username already exists.", "error")
        except sqlite3.Error as err:
            flash(f"Database Error: {err}", "error")
        finally:
            if 'conn' in locals():
                conn.close()
    return render_template('register.html')

@app.route('/cars')
def cars():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    try:
        conn = get_db_connection()
        all_cars = conn.execute("SELECT * FROM cars").fetchall()
        stats = conn.execute("""
            SELECT COUNT(*) as total_purchases, COALESCE(SUM(total_price), 0) as total_revenue
            FROM purchases
        """).fetchone()
        conn.close()
        return render_template('cars.html', cars=all_cars, stats=stats)
    except sqlite3.Error as err:
        flash(f"Database Error: {err}", "error")
        return render_template('cars.html', cars=[], stats={'total_purchases': 0, 'total_revenue': 0})

@app.route('/car/<int:car_id>')
def car_detail(car_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    try:
        conn = get_db_connection()
        car = conn.execute("SELECT * FROM cars WHERE id=?", (car_id,)).fetchone()
        conn.close()
        if not car:
            flash("Vehicle not found", "error")
            return redirect(url_for('cars'))
        return render_template('car_detail.html', car=car)
    except sqlite3.Error as err:
        flash(f"Database Error: {err}", "error")
        return redirect(url_for('cars'))

@app.route('/buy/<int:car_id>', methods=['POST'])
def buy(car_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    try:
        conn = get_db_connection()
        car = conn.execute("SELECT * FROM cars WHERE id=?", (car_id,)).fetchone()
        
        if car:
            user_id = session['user_id']
            username = session['username']
            now = datetime.now()
            date_str = now.strftime("%Y-%m-%d %H:%M:%S")
            
            # Read Config Options
            color = request.form.get('color', 'Standard')
            battery = request.form.get('battery', 'Standard Range')
            autopilot = 1 if request.form.get('autopilot') else 0
            
            # Calculate final price securely
            final_price = float(car['price'])
            if battery == 'Long Range (+ $8,500)':
                final_price += 8500.00
            elif battery == 'Performance (+ $15,000)':
                final_price += 15000.00
                
            if autopilot:
                final_price += 12000.00
                
            # Log to DB
            conn.execute("""
                INSERT INTO purchases (user_id, car_id, color, battery_capacity, autopilot, total_price, date) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (user_id, car_id, color, battery, autopilot, final_price, date_str))
            conn.commit()
            
            # Log to CSV
            with open(CSV_FILE, mode='a', newline='') as f:
                writer = csv.writer(f)
                autopilot_text = 'Yes' if autopilot else 'No'
                writer.writerow([username, car['name'], color, battery, autopilot_text, final_price, date_str])
                
            flash(f"Successfully configured and purchased {car['name']}!", "success")
        conn.close()
    except sqlite3.Error as err:
        flash(f"Database Error: {err}", "error")
        
    return redirect(url_for('cars'))

@app.route('/history')
def history():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    try:
        conn = get_db_connection()
        user_purchases = conn.execute("""
            SELECT p.id, p.color, p.battery_capacity, p.autopilot, p.total_price, p.date,
                   c.name, c.image_url
            FROM purchases p
            JOIN cars c ON p.car_id = c.id
            WHERE p.user_id = ?
            ORDER BY p.date DESC
        """, (session['user_id'],)).fetchall()
        conn.close()
        return render_template('history.html', purchases=user_purchases)
    except sqlite3.Error as err:
        flash(f"Database Error: {err}", "error")
        return redirect(url_for('cars'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    tableau_url = "https://public.tableau.com/views/YourDashboard/Sheet1?:language=en-US&:display_count=n&:origin=viz_share_link"
    return render_template('dashboard.html', tableau_url=tableau_url)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    init_csv()
    app.run(debug=True, port=5000)
