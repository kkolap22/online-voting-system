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