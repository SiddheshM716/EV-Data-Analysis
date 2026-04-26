-- SQL Schema for MySQL / SQLite
-- Note: Provide this file so that it executes properly with either SQLite or MySQL.
-- For MySQL, you might change `INTEGER PRIMARY KEY AUTOINCREMENT` to `INT AUTO_INCREMENT PRIMARY KEY`.

CREATE TABLE IF NOT EXISTS file_uploads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename VARCHAR(255) NOT NULL,
    filepath VARCHAR(255) NOT NULL,
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ev_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id VARCHAR(50),
    make VARCHAR(100),
    model VARCHAR(100),
    year INTEGER,
    ev_type VARCHAR(50),
    electric_range INTEGER,
    state VARCHAR(50)
);
