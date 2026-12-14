import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Shweta@123")
DB_NAME = os.getenv("DB_NAME", "abhi")


def init_db():
    """Automatically create database and required tables if they don't exist."""
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cursor.execute(f"USE `{DB_NAME}`")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                email VARCHAR(150) NOT NULL UNIQUE,
                phone VARCHAR(20),
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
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
            )
        """)

        cursor.execute("""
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
            )
        """)

        cursor.execute("SELECT COUNT(*) FROM items")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO items (item_type, item_name, category, colour, event_date, location, description, image_url, status) VALUES
                ('lost', 'Lost Phone', 'Electronics', 'Black', CURDATE(), 'Noida Sector 62', 'Black smartphone lost near metro station.', 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&w=400&q=80', 'open'),
                ('found', 'Found Backpack', 'Bag', 'Grey', CURDATE(), 'Ghaziabad', 'Grey laptop backpack found near bus stand.', 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=400&q=80', 'open'),
                ('lost', 'Lost Glasses', 'Other', 'Black', CURDATE(), 'Indirapuram', 'Black frame prescription spectacles.', 'https://images.unsplash.com/photo-1574258495973-f010dfbb5371?auto=format&fit=crop&w=400&q=80', 'open'),
                ('found', 'Found Bottle', 'Other', 'Steel', CURDATE(), 'Vaishali', 'Insulated steel water bottle found in park.', 'https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=400&q=80', 'open')
            """)

        conn.commit()
        cursor.close()
        conn.close()
        print(f"Database '{DB_NAME}' and tables verified successfully!")
    except Error as e:
        print(f"MySQL Init Error: {e}")


def get_db_connection():
    """Create and return a MySQL database connection."""
    try:
        return mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
        )
    except Error as e:
        print(f"MySQL Connection Error: {e}")
        return None
