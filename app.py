from flask import Flask, render_template, request, redirect, url_for, flash
import os
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "super_secret_key"
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Database Setup (SQLite for ease of use, compatible with standard SQL concepts)
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    with open('database.sql', 'r') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()

import csv

@app.route('/')
def index():
    # Fetch computed stats from raw EV data inside the DB instead of mocked uploads
    conn = get_db_connection()
    try:
        # Get count of parsed records
        total_vehicles = conn.execute('SELECT COUNT(*) FROM ev_data').fetchone()[0]
        
        # Calculate average Electric Range
        avg_range_val = conn.execute('SELECT AVG(electric_range) FROM ev_data').fetchone()[0]
        avg_range = round(float(avg_range_val), 1) if avg_range_val else 0
        
        # Get Top Auto Maker
        top_make_row = conn.execute('SELECT make, COUNT(*) as count FROM ev_data GROUP BY make ORDER BY count DESC LIMIT 1').fetchone()
        top_make = top_make_row['make'] if top_make_row else "None"
        
    except sqlite3.OperationalError:
        total_vehicles = 0
        avg_range = 0
        top_make = "None"
    conn.close()
    
    return render_template('index.html', total=total_vehicles, avg_range=avg_range, top_make=top_make)

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        
        file = request.files['file']
        
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
            
        if file and file.filename.endswith('.csv'):
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filepath)
            
            try:
                conn = get_db_connection()
                # Log upload metadata
                conn.execute('INSERT INTO file_uploads (filename, filepath) VALUES (?, ?)', (file.filename, filepath))
                
                # ACTUAL PARSING: Ingest the CSV directly into the structured Data Warehouse
                with open(filepath, mode='r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        conn.execute('''
                            INSERT INTO ev_data 
                            (vehicle_id, make, model, year, ev_type, electric_range, state)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            row.get('Vehicle ID', 'Unknown'),
                            row.get('Make', 'Unknown'),
                            row.get('Model', 'Unknown'),
                            row.get('Year', 0),
                            row.get('EV Type', 'Unknown'),
                            row.get('Electric Range (Miles)', 0),
                            row.get('State', 'NA')
                        ))
                conn.commit()
                conn.close()
            except Exception as e:
                flash(f'Database Error: {str(e)}')
                return redirect(request.url)
            
            flash('Data Pipeline Success: CSV perfectly scanned & appended to Database!')
            return redirect(url_for('index'))
        else:
            flash('Only CSV files are allowed')
            return redirect(request.url)
            
    return render_template('upload.html')

if __name__ == '__main__':
    # Initialize DB (if needed)
    if not os.path.exists('database.db') and os.path.exists('database.sql'):
        init_db()
    
    app.run(debug=True, port=5000)
