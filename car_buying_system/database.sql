CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS cars (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    image_url VARCHAR(255) DEFAULT '',
    range_miles INTEGER NOT NULL DEFAULT 300,
    top_speed_mph INTEGER NOT NULL DEFAULT 150,
    acceleration_0_60 DECIMAL(3, 1) NOT NULL DEFAULT 4.0,
    description TEXT
);

CREATE TABLE IF NOT EXISTS purchases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    car_id INTEGER NOT NULL,
    color VARCHAR(50),
    battery_capacity VARCHAR(50),
    autopilot BOOLEAN DEFAULT 0,
    total_price DECIMAL(10, 2) NOT NULL,
    date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (car_id) REFERENCES cars(id)
);

-- Insert sample EV cars
INSERT INTO cars (name, price, image_url, range_miles, top_speed_mph, acceleration_0_60, description) VALUES
('Aura EV Sedan', 45000.00, 'images/ev_sedan_1777199254207.png', 320, 140, 4.5, 'The perfect balance of luxury and performance for your daily commute. The Aura Sedan sets the standard for modern electric driving.'),
('Aeon Ridge SUV', 65500.00, 'images/ev_suv_1777199268600.png', 340, 130, 4.8, 'Built for any terrain. The Aeon Ridge SUV brings uncompromised electric power, advanced towing capacity, and family-sized comfort to all your adventures.'),
('Velocity Sports', 125000.00, 'images/ev_sports_1777199283743.png', 400, 200, 2.1, 'Pure unadulterated electric speed. Velocity pushes the limits of physics with an aggressive aerodynamic stance and track-ready performance.'),
('Aether Truck', 75000.00, 'images/ev_truck_1777199300313.png', 350, 110, 5.0, 'Work ready, trail ready. The Aether Truck boasts a heavy-duty bed, off-road suspension, and a massive battery that can power your tools on the job site.');
