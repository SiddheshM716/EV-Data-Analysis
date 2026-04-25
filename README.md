# Tableau EV Analytics Dashboard

This is a Flask-based web application that serves as a demonstration of integrating a Python backend, HTML/CSS frontend, and a Tableau data visualization dashboard.

## Project Structure

```text
Tableau Project/
│
├── app.py                  # Main Flask application (Backend & Routing)
├── database.sql            # SQL schema for tracking uploaded file metadata
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
│
├── static/
│   └── style.css           # Modern CSS styling
│
├── templates/
│   ├── index.html          # Main Dashboard containing Tableau Iframe & stats
│   └── upload.html         # CSV upload form
│
└── uploads/                # Directory where uploaded CSVs are saved
```

## How to Run

1. **Install Python Dependencies:**
   Ensure you have Python installed, then run:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application:**
   Start the Flask application using Python:
   ```bash
   python app.py
   ```
   *(Note: The SQLite database `database.db` will automatically initialize based on `database.sql` upon the first run.)*

3. **View the Dashboard:**
   Open your web browser and navigate to `http://127.0.0.1:5000/`.

---

## VIVA Explanation

**1. How do the Frontend, Backend, and Tableau interact?**
- **Frontend (HTML/CSS):** Provides the User Interface. We built two pages: `index.html` for viewing analytics and `upload.html` for depositing new data. The frontend sends HTTP requests (GET and POST) to our server when navigating or uploading files. 
- **Tableau (Visualization):** Tableau Public hosts our pre-processed visual dashboard. We embed this directly into the `index.html` template using an `iframe`/`<object>` script tag provided by Tableau. This allows us to display complex graphical data natively within our app without building charting libraries from scratch.
- **Backend (Python Flask):** Acts as the controller. It receives routing requests from the browser, handles CSV file uploads, directly interacts with the database to log file metadata, and dynamically passes backend context variables (like the number of uploaded files) to the frontend using the Jinja2 templating engine.

**2. How does the data flow in the system?**
- **Upload Flow:** The user goes to the `/upload` route and submits a CSV file. The browser sends this via an HTTP POST request to Flask. Flask saves the physical file to the local `/uploads` directory and simultaneously records the `filename` and `upload date` in a SQLite database. 
- **View Flow:** The user navigates to the `/` route. Before rendering the page, Flask queries the database via SQL to count how many uploads have occurred and what the most recent one is. Flask injects this data into the HTML template (`index.html`). At the same time, the browser independently executes the embedded Tableau script, which reaches out to Tableau Public servers to fetch and render the live visualization. 

**3. Database Choice:**
- For ease of execution on any machine, the project is configured to use Python's built-in `sqlite3` driver. This creates a local `.db` file using standard SQL commands. The provided `database.sql` schema is highly standard, meaning if we wanted to migrate to a MySQL server, we would merely point our connection string to the MySQL server and execute the same schema.
