-- FindIt: Smart Lost & Found Portal - MySQL Database Schema
CREATE DATABASE IF NOT EXISTS abhi CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE abhi;

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(20),
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Items Table (Both Lost and Found items)
CREATE TABLE IF NOT EXISTS items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    item_type ENUM('lost', 'found') NOT NULL DEFAULT 'lost',
    item_name VARCHAR(120) NOT NULL,
    category VARCHAR(80) NOT NULL,
    colour VARCHAR(50),
    event_date DATE NOT NULL,
    location VARCHAR(180) NOT NULL,
    description TEXT,
    image_url VARCHAR(255),
    status ENUM('open', 'claimed', 'resolved') NOT NULL DEFAULT 'open',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_items_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Claims / Reconnect Requests Table
CREATE TABLE IF NOT EXISTS claims (
    id INT AUTO_INCREMENT PRIMARY KEY,
    item_id INT NOT NULL,
    claimer_name VARCHAR(100) NOT NULL,
    claimer_email VARCHAR(150) NOT NULL,
    claimer_phone VARCHAR(20),
    message TEXT NOT NULL,
    status ENUM('pending', 'approved', 'rejected') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_claims_item FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE CASCADE
);

-- Seed Sample Items
INSERT INTO items (item_type, item_name, category, colour, event_date, location, description, image_url, status) VALUES
('lost', 'Lost Phone', 'Electronics', 'Black', CURDATE(), 'Noida Sector 62', 'Black smartphone lost near metro station.', 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&w=400&q=80', 'open'),
('found', 'Found Backpack', 'Bag', 'Grey', CURDATE(), 'Ghaziabad', 'Grey laptop backpack found near bus stand.', 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=400&q=80', 'open'),
('lost', 'Lost Glasses', 'Other', 'Black', CURDATE(), 'Indirapuram', 'Black frame prescription spectacles.', 'https://images.unsplash.com/photo-1574258495973-f010dfbb5371?auto=format&fit=crop&w=400&q=80', 'open'),
('found', 'Found Bottle', 'Other', 'Steel', CURDATE(), 'Vaishali', 'Insulated steel water bottle found in park.', 'https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=400&q=80', 'open');
