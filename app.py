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

@app.route('/')
def index():
    # Fetch recent uploads to display in summary
    conn = get_db_connection()
    # Handle case where table might not exist yet
    try:
        uploads = conn.execute('SELECT * FROM file_uploads ORDER BY upload_date DESC LIMIT 5').fetchall()
        total_uploads = conn.execute('SELECT COUNT(*) FROM file_uploads').fetchone()[0]
    except sqlite3.OperationalError:
        uploads = []
        total_uploads = 0
    conn.close()
    
    return render_template('index.html', uploads=uploads, total_uploads=total_uploads)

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
            
            # Save metadata to database
            try:
                conn = get_db_connection()
                conn.execute('INSERT INTO file_uploads (filename, filepath) VALUES (?, ?)',
                             (file.filename, filepath))
                conn.commit()
                conn.close()
            except sqlite3.OperationalError:
                flash('Database Error: Tables not created.')
                return redirect(request.url)
            
            flash('File successfully uploaded')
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
