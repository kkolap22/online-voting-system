from flask import Flask, render_template, request, redirect, url_for, session, flash, abort, jsonify
from flask_mysqldb import MySQL
import MySQLdb
import re
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import csv
from dotenv import load_dotenv
import io
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Configure secret key for session (fixed key so sessions survive restarts)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-change-this-in-production')

# Configure MySQL connection
app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST', '127.0.0.1')
app.config['MYSQL_USER'] = os.getenv('MYSQL_USER', 'root')
app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD', '')
app.config['MYSQL_DB'] = os.getenv('MYSQL_DB', 'voting_system')

# Initialize MySQL
mysql = MySQL(app)

# Email configuration for OTP sending
EMAIL_ADDRESS = os.getenv('EMAIL_ADDRESS', 'your_email@gmail.com')
EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD', 'your_email_password')

# Suppress favicon 404
@app.route('/favicon.ico')
def favicon():
    abort(404)


# Function to send OTP via email
def send_otp(email, otp):
    msg = MIMEMultipart()
    msg['From'] = EMAIL_ADDRESS
    msg['To'] = email
    msg['Subject'] = "Your OTP for Voting System Login"
    
    body = f"Your OTP for login is: {otp}. This OTP is valid for 5 minutes."
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        text = msg.as_string()
        server.sendmail(EMAIL_ADDRESS, email, text)
        server.quit()
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

# Route for home page
@app.route('/')
def home():
    return render_template('index.html')

# Route for voter registration (admin function)
@app.route('/admin/register_voter', methods=['GET', 'POST'])
def register_voter():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    msg = ''
    if request.method == 'POST':
        voter_id = request.form['voter_id']
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        password = generate_password_hash(request.form['password'])
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM voters WHERE voter_id = %s OR email = %s', (voter_id, email))
        account = cursor.fetchone()
        
        if account:
            msg = 'Voter already exists!'
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            msg = 'Invalid email address!'
        elif not re.match(r'[A-Za-z0-9]+', voter_id):
            msg = 'Voter ID must contain only characters and numbers!'
        else:
            cursor.execute('INSERT INTO voters VALUES (%s, %s, %s, %s, %s, %s)', 
                         (voter_id, name, email, phone, password, 0))
            mysql.connection.commit()
            msg = 'Voter registered successfully!'
    
    return render_template('admin/register_voter.html', msg=msg)

# Route for voter login
@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ''
    if request.method == 'POST':
        voter_id = request.form['voter_id']
        password = request.form['password']
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM voters WHERE voter_id = %s', (voter_id,))
        account = cursor.fetchone()
        
        if account and check_password_hash(account['password'], password):
            otp = str(random.randint(100000, 999999))
            session['otp'] = otp
            session['voter_id'] = voter_id
            session['email'] = account['email']
            session['otp_time'] = datetime.now().timestamp()
            
            if send_otp(account['email'], otp):
                return redirect(url_for('verify_otp'))
            else:
                msg = 'Failed to send OTP. Please try again.'
        else:
            msg = 'Invalid Voter ID or Password!'
    
    return render_template('login.html', msg=msg)

# Route for OTP verification
@app.route('/verify_otp', methods=['GET', 'POST'])
def verify_otp():
    msg = ''
    if 'otp' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        user_otp = request.form['otp']
        stored_otp = session['otp']
        otp_time = session['otp_time']
        
        current_time = datetime.now().timestamp()
        if current_time - otp_time > 300:
            msg = 'OTP has expired. Please try again.'
            session.pop('otp', None)
            session.pop('otp_time', None)
            return redirect(url_for('login'))
        
        if user_otp == stored_otp:
            session['logged_in'] = True
            session.pop('otp', None)
            session.pop('otp_time', None)
            return redirect(url_for('voting_page'))
        else:
            msg = 'Invalid OTP. Please try again.'
    
    return render_template('verify_otp.html', msg=msg)

# Route for voting page
@app.route('/voting', methods=['GET', 'POST'])
def voting_page():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    voter_id = session['voter_id']
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT has_voted FROM voters WHERE voter_id = %s', (voter_id,))
    voter = cursor.fetchone()
    
    if voter['has_voted'] == 1:
        return render_template('already_voting.html')
    
    cursor.execute('SELECT * FROM parties')
    parties = cursor.fetchall()
    
    if request.method == 'POST':
        party_id = request.form['party']
        
        cursor.execute('UPDATE voters SET has_voted = 1 WHERE voter_id = %s', (voter_id,))
        cursor.execute('UPDATE parties SET votes = votes + 1 WHERE party_id = %s', (party_id,))
        mysql.connection.commit()
        
        session.pop('logged_in', None)
        session.pop('voter_id', None)
        
        return render_template('vote_success.html')
    
    return render_template('voting.html', parties=parties)

# Route for admin login
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    msg = ''
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM admins WHERE username = %s', (username,))
        admin = cursor.fetchone()
        
        if admin and check_password_hash(admin['password'], password):
            session['admin_logged_in'] = True
            session['admin_id'] = admin['admin_id']
            return redirect(url_for('admin_dashboard'))
        else:
            msg = 'Invalid Username or Password!'
    
    return render_template('admin/login.html', msg=msg)

# Route for admin dashboard
@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    return render_template('admin/dashboard.html')

# Route for managing parties
@app.route('/admin/manage_parties', methods=['GET', 'POST'])
def manage_parties():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    msg = ''
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    if request.method == 'POST' and 'party_name' in request.form:
        party_name = request.form['party_name']
        party_symbol = request.form['party_symbol']
        
        cursor.execute('INSERT INTO parties (party_name, party_symbol, votes) VALUES (%s, %s, %s)', 
                     (party_name, party_symbol, 0))
        mysql.connection.commit()
        msg = 'Party added successfully!'
    
    cursor.execute('SELECT * FROM parties')
    parties = cursor.fetchall()
    
    return render_template('admin/manage_parties.html', parties=parties, msg=msg)

# Route for deleting a party
@app.route('/admin/delete_party/<int:party_id>')
def delete_party(party_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('DELETE FROM parties WHERE party_id = %s', (party_id,))
    mysql.connection.commit()
    
    return redirect(url_for('manage_parties'))

# Route for viewing results
@app.route('/admin/results')
def view_results():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT * FROM parties ORDER BY votes DESC')
    results = cursor.fetchall()
    
    cursor.execute('SELECT COUNT(*) as total FROM voters')
    total_voters = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) as voted FROM voters WHERE has_voted = 1')
    votes_cast = cursor.fetchone()['voted']
    
    return render_template('admin/results.html', results=results, total_voters=total_voters, votes_cast=votes_cast)

# ============================================================
# API Route: Dashboard Data (JSON)
# Called by: dashboard.html via fetch('/admin/api/dashboard-data')
# Returns: JSON with totalVoters, votesCast, turnoutPercentage,
#           totalParties, and a parties array
# ============================================================
@app.route('/admin/api/dashboard-data')
def dashboard_data():
    # Block access if admin is not logged in
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    # Create a dictionary cursor so results come as dicts, not tuples
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    # Count total registered voters
    cursor.execute('SELECT COUNT(*) as total FROM voters')
    total_voters = cursor.fetchone()['total']
    
    # Count voters who have already cast their vote (has_voted = 1)
    cursor.execute('SELECT COUNT(*) as voted FROM voters WHERE has_voted = 1')
    votes_cast = cursor.fetchone()['voted']
    
    # Calculate turnout percentage; avoid division by zero
    if total_voters > 0:
        turnout = round((votes_cast / total_voters * 100), 2)
    else:
        turnout = 0
    
    # Count total number of political parties
    cursor.execute('SELECT COUNT(*) as total FROM parties')
    total_parties = cursor.fetchone()['total']
    
    # Get each party's name and vote count for the bar chart
    cursor.execute('SELECT party_name as name, votes FROM parties')
    parties = cursor.fetchall()
    
    # Return everything as a JSON response
    return jsonify({
        'totalVoters': total_voters,       # For the "Total Voters" stat card
        'votesCast': votes_cast,           # For the "Votes Cast" stat card
        'turnoutPercentage': turnout,      # For the "Turnout" stat card
        'totalParties': total_parties,     # For the "Parties" stat card
        'parties': parties                 # Array of {name, votes} for Chart.js
    })

# ============================================================
# API Route: Get All Voters (JSON)
# Called by: register_voter.html via fetch('/admin/api/voters')
# Returns: JSON array of voter objects (without passwords)
# ============================================================
@app.route('/admin/api/voters')
def api_voters():
    # Block access if admin is not logged in
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    # Select all voters but EXCLUDE the password column for security
    cursor.execute('SELECT voter_id, name, email, phone, has_voted FROM voters')
    voters = cursor.fetchall()
    
    # Return the list as JSON — JavaScript will build the table rows
    return jsonify(voters)

# ============================================================
# Route: Bulk Register Voters via CSV Upload
# Called by: register_voter.html's CSV upload form
# Expects: A CSV file with columns: voter_id, name, email, phone, password
# ============================================================
@app.route('/admin/register_voter_bulk', methods=['POST'])
def register_voter_bulk():
    # Block access if admin is not logged in
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    msg = ''
    
    # Check if a file was actually uploaded in the request
    if 'csv_file' not in request.files:
        flash('No file uploaded!')
        return redirect(url_for('register_voter'))
    
    file = request.files['csv_file']
    
    # Check if the user selected a file (empty filename means no selection)
    if file.filename == '':
        flash('No file selected!')
        return redirect(url_for('register_voter'))
    
    # Only accept .csv files
    if not file.filename.endswith('.csv'):
        flash('Please upload a CSV file!')
        return redirect(url_for('register_voter'))
    
    try:
        # Read the uploaded file bytes and decode to UTF-8 text
        stream = io.StringIO(file.stream.read().decode('UTF-8'))
        
        # Parse the CSV — csv.DictReader uses the first row as column headers
        csv_reader = csv.DictReader(stream)
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        success_count = 0  # Track how many voters were successfully added
        error_count = 0    # Track how many failed (duplicates, bad data)
        
        # Loop through each row in the CSV file
        for row in csv_reader:
            try:
                # Extract each field from the CSV row
                voter_id = row['voter_id'].strip()
                name = row['name'].strip()
                email = row['email'].strip()
                phone = row['phone'].strip()
                # Hash the password before storing (never store plain text!)
                password = generate_password_hash(row['password'].strip())
                
                # Check if this voter_id or email already exists
                cursor.execute('SELECT * FROM voters WHERE voter_id = %s OR email = %s', 
                             (voter_id, email))
                existing = cursor.fetchone()
                
                if existing:
                    # Skip duplicates — don't overwrite existing voters
                    error_count += 1
                    continue
                
                # Insert the new voter with has_voted = 0 (hasn't voted yet)
                cursor.execute('INSERT INTO voters VALUES (%s, %s, %s, %s, %s, %s)',
                             (voter_id, name, email, phone, password, 0))
                success_count += 1
                
            except Exception:
                # If any row has bad data (missing columns, etc.), skip it
                error_count += 1
                continue
        
        # Commit all successful inserts to the database at once
        mysql.connection.commit()
        
        # Show a summary message to the admin
        flash(f'Bulk registration complete! {success_count} added, {error_count} skipped.')
        
    except Exception as e:
        flash(f'Error processing CSV file: {str(e)}')
    
    return redirect(url_for('register_voter'))

# ============================================================
# Route: Edit a Party
# Called by: manage_parties.html edit icon link
# GET: Shows a form pre-filled with the party's current data
# POST: Updates the party name and symbol in the database
# ============================================================
@app.route('/admin/edit_party/<int:party_id>', methods=['GET', 'POST'])
def edit_party(party_id):
    # Block access if admin is not logged in
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    if request.method == 'POST':
        # Get the updated values from the form
        party_name = request.form['party_name']
        party_symbol = request.form['party_symbol']
        
        # Update this party's record in the database
        cursor.execute('UPDATE parties SET party_name = %s, party_symbol = %s WHERE party_id = %s',
                      (party_name, party_symbol, party_id))
        mysql.connection.commit()
        
        # Redirect back to the manage parties page
        return redirect(url_for('manage_parties'))
    
    # GET request: Fetch the party's current data to pre-fill the form
    cursor.execute('SELECT * FROM parties WHERE party_id = %s', (party_id,))
    party = cursor.fetchone()
    
    # If the party doesn't exist, redirect back
    if not party:
        return redirect(url_for('manage_parties'))
    
    # Render the edit form template with the party data
    return render_template('admin/edit_party.html', party=party)

# ============================================================
# Route: Delete a Voter (AJAX)
# Called by: register_voter.html JavaScript via fetch DELETE request
# Returns: JSON response indicating success or failure
# ============================================================
@app.route('/admin/delete_voter/<voter_id>', methods=['DELETE'])
def delete_voter(voter_id):
    # Block access if admin is not logged in
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Delete the voter with the given ID from the database
        cursor.execute('DELETE FROM voters WHERE voter_id = %s', (voter_id,))
        mysql.connection.commit()
        
        # Return success JSON — the JavaScript will remove the row from the table
        return jsonify({'success': True})
        
    except Exception as e:
        # If something goes wrong, return an error JSON
        return jsonify({'success': False, 'error': str(e)})

# Route for admin logout
@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    session.pop('admin_id', None)
    return redirect(url_for('admin_login'))

# Route for voter logout
@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    session.pop('voter_id', None)
    return redirect(url_for('home'))

# Main driver
if __name__ == '__main__':
    app.run(debug=True)