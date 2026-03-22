-- ============================================================
-- DATABASE SETUP SCRIPT FOR ONLINE VOTING SYSTEM
-- Run this script in MySQL to create the database and tables
-- ============================================================

-- Step 1: Create the database
-- 'IF NOT EXISTS' prevents errors if the database already exists
CREATE DATABASE IF NOT EXISTS voting_system;

-- Step 2: Switch to the new database
-- All subsequent commands will run inside this database
USE voting_system;

-- ============================================================
-- Step 3: Create the ADMINS table
-- Stores administrator login credentials
-- ============================================================
CREATE TABLE IF NOT EXISTS admins (
    admin_id INT AUTO_INCREMENT PRIMARY KEY,  -- Unique ID, auto-increments (1, 2, 3...)
    username VARCHAR(100) NOT NULL UNIQUE,     -- Login username, must be unique
    password VARCHAR(255) NOT NULL             -- Hashed password (Werkzeug hash is ~160 chars)
);

-- ============================================================
-- Step 4: Create the VOTERS table
-- Stores registered voter information
-- ============================================================
CREATE TABLE IF NOT EXISTS voters (
    voter_id VARCHAR(50) PRIMARY KEY,          -- Unique voter ID (e.g., "V001"), used for login
    name VARCHAR(100) NOT NULL,                -- Full name of the voter
    email VARCHAR(100) NOT NULL UNIQUE,        -- Email address (unique, used for OTP delivery)
    phone VARCHAR(15),                         -- Phone number (optional)
    password VARCHAR(255) NOT NULL,            -- Hashed password
    has_voted TINYINT DEFAULT 0                -- 0 = hasn't voted, 1 = has voted (prevents double voting)
);

-- ============================================================
-- Step 5: Create the PARTIES table
-- Stores political parties and their vote counts
-- ============================================================
CREATE TABLE IF NOT EXISTS parties (
    party_id INT AUTO_INCREMENT PRIMARY KEY,   -- Unique party ID, auto-increments
    party_name VARCHAR(100) NOT NULL,          -- Name of the political party
    party_symbol VARCHAR(50),                  -- Symbol (emoji or short text, e.g., "🌸")
    votes INT DEFAULT 0                        -- Total votes received (starts at 0)
);

-- ============================================================
-- Step 6: Insert a default admin account
-- Password: admin123
-- The hash below was generated using Werkzeug's generate_password_hash('admin123')
-- 
-- IMPORTANT: To generate your own hash, run this Python code:
--   from werkzeug.security import generate_password_hash
--   print(generate_password_hash('your_password_here'))
-- Then replace the hash below with your output.
-- ============================================================
INSERT INTO admins (username, password) VALUES 
('admin', 'pbkdf2:sha256:600000$0hOpZqjT83fxtNWR$e517f0e8a1cb6c0b4ecf9097d562414f1431d12ce26975d75f07b208891dd8c4');

-- ============================================================
-- Step 7: Insert some sample parties (optional — for testing)
-- ============================================================
INSERT INTO parties (party_name, party_symbol, votes) VALUES
('Democratic Party', '🔵', 0),
('Republican Party', '🔴', 0),
('Green Party', '🟢', 0);

-- ============================================================
-- DONE! The database is ready.
-- Now run: python app.py
-- Access at: http://127.0.0.1:5000
-- ============================================================
