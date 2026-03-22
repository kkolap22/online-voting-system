# Online Voting System

An Online Voting System built using **Flask (Python)** and **MySQL**, designed to allow users to securely vote for their preferred party. The project includes an admin portal for voter registration, party management, and viewable results, alongside an OTP-based login system for voters.

---

## 🚀 Features

### Admin Portal
- **Admin Dashboard**: Real-time analytics showing total voters, total votes cast, and voting turnout.
- **Voter Registration**: Admin can register voters individually or bulk import them using a CSV file.
- **Party Management**: Admin can add, edit, and delete political parties along with their symbols.
- **Results Tracking**: Live update of election results.

### Voter Portal
- **Secure Login**: Access secured with Voter ID and Password.
- **OTP Verification**: Multi-factor authentication using OTP sent to the registered email address.
- **Voting Station**: Secure one-time voting process. Prevents double voting.

---

## 🛠️ Tech Stack
- **Backend:** Python (Flask, Flask-MySQLdb, Werkzeug for Password Hashing)
- **Frontend:** HTML5, CSS3, JavaScript (Fetch API, Chart.js for Admin Analytics)
- **Database:** MySQL
- **Environment:** dotenv (for loading environment variables safely)

---

## ⚙️ How to Setup the Project locally

### 1. Prerequisites
You must have the following installed on your local machine:
1. [Python (3.8+ recommended)](https://www.python.org/downloads/)
2. [MySQL Server](https://dev.mysql.com/downloads/installer/)

### 2. Database Setup
1. Open your MySQL client (like MySQL Workbench, phpMyAdmin or MySQL CLI).
2. Execute the included SQL file: `database_setup.sql`.
   This will create the `voting_system` database, its tables (`admins`, `voters`, `parties`), and add a default admin user.

### 3. Application Setup
1. Clone or extract this project folder to your local machine.
2. Open a terminal in the main directory.
3. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

### 4. Configuration
1. Open the `.env` file in the project's root folder.
2. Update the MySQL configurations (`MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`) according to your local setup.
3. **Important:** For the OTP functionality to work, update `EMAIL_ADDRESS` and `EMAIL_PASSWORD`. You need to use a standard Gmail App Password for this in Google Account settings if you use Gmail.

### 5. Running the Application
1. Start the Flask test server:
   ```bash
   python app.py
   ```
2. The server will start on `http://127.0.0.1:5000/`.

---

## 🔐 Default Credentials

- **Admin Login Endpoint:** `http://127.0.0.1:5000/admin`
- **Default Username:** `admin`
- **Default Password:** `admin123`

*(You can add voters from the Admin Dashboard after successful login)*

---

## 📚 Project Structure

- `app.py`: The main flask application and routing configuration.
- `database_setup.sql`: Database schema definition and seed data.
- `.env`: Environment variables file mapping.
- `requirements.txt`: List of python dependencies.
- `templates/`: HTML structures and frontend interfaces.
- `static/css`: Custom Stylesheets.

---

### Author / Student Details
> **Replace this text with your Name, Roll Number, and Batch** before submitting to your teacher!
