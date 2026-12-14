USE ride_booking_db;

CREATE TABLE IF NOT EXISTS User (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('passenger', 'driver') NOT NULL DEFAULT 'passenger',
    availability_status ENUM('available', 'unavailable', 'offline') NOT NULL DEFAULT 'offline'
);