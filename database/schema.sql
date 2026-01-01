-- ==========================================================
--   TRAVEL PRICE TRACKER - FULL DATABASE SETUP 
--   Author : Akash Ghosh 
-- ==========================================================

-- 1. CREATE DATABASE
DROP DATABASE IF EXISTS travel_price_tracker;
CREATE DATABASE travel_price_tracker;
USE travel_price_tracker;

-- ==========================================================
-- 2. TRIPS TABLE
-- ==========================================================
CREATE TABLE trips (
    trip_id INT AUTO_INCREMENT PRIMARY KEY,
    origin VARCHAR(50) NOT NULL,
    destination VARCHAR(50) NOT NULL,
    depart_date DATE NOT NULL,
    return_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_trips_dates (depart_date, return_date),
    INDEX idx_trips_destination (destination)
);

-- ==========================================================
-- 3. FLIGHT SOURCES
-- ==========================================================
CREATE TABLE flight_sources (
    source_id INT AUTO_INCREMENT PRIMARY KEY,
    source_name VARCHAR(100) NOT NULL,
    source_url VARCHAR(255) NOT NULL
);

INSERT INTO flight_sources (source_name, source_url)
VALUES
('Google Flights', 'https://www.google.com/travel/flights'),
('Kayak', 'https://www.kayak.com'),
('Skyscanner', 'https://www.skyscanner.com');

-- ==========================================================
-- 4. FLIGHT PRICES TABLE
-- ==========================================================
CREATE TABLE flight_prices (
    price_id INT AUTO_INCREMENT PRIMARY KEY,
    trip_id INT NOT NULL,
    source_id INT NOT NULL,
    airline VARCHAR(100),
    price DECIMAL(10,2) NOT NULL,
    retrieved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (trip_id) REFERENCES trips(trip_id) ON DELETE CASCADE,
    FOREIGN KEY (source_id) REFERENCES flight_sources(source_id) ON DELETE CASCADE,
    INDEX idx_flight_prices_trip (trip_id),
    INDEX idx_flight_prices_retrieved (retrieved_at)
);

-- ==========================================================
-- 5. HOTEL SOURCES
-- ==========================================================
CREATE TABLE hotel_sources (
    source_id INT AUTO_INCREMENT PRIMARY KEY,
    source_name VARCHAR(100) NOT NULL,
    source_url VARCHAR(255) NOT NULL
);

INSERT INTO hotel_sources (source_name, source_url)
VALUES
('Booking.com', 'https://www.booking.com'),
('Hotels.com', 'https://www.hotels.com'),
('Expedia', 'https://www.expedia.com');

-- ==========================================================
-- 6. HOTEL PRICES TABLE
-- ==========================================================
CREATE TABLE hotel_prices (
    price_id INT AUTO_INCREMENT PRIMARY KEY,
    trip_id INT NOT NULL,
    source_id INT NOT NULL,
    hotel_name VARCHAR(150),
    price DECIMAL(10,2) NOT NULL,
    rating DECIMAL(3,1),
    retrieved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (trip_id) REFERENCES trips(trip_id) ON DELETE CASCADE,
    FOREIGN KEY (source_id) REFERENCES hotel_sources(source_id) ON DELETE CASCADE,
    INDEX idx_hotel_prices_trip (trip_id),
    INDEX idx_hotel_prices_retrieved (retrieved_at),
    INDEX idx_hotel_prices_rating (rating)
);

-- ==========================================================
-- 7. VERIFICATION QUERIES
-- ==========================================================
-- Show all tables
SHOW TABLES;

-- Show table structures
DESCRIBE trips;
DESCRIBE flight_sources;
DESCRIBE flight_prices;
DESCRIBE hotel_sources;
DESCRIBE hotel_prices;

-- Verify source data
SELECT * FROM flight_sources;
SELECT * FROM hotel_sources;

-- ==========================================================
-- END OF SCRIPT
-- ==========================================================