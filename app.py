from flask import Flask, render_template, request, redirect, url_for, session
import pymysql as sql

app = Flask(__name__)

app.secret_key = 'adventure_crew_secret_key_123' 


@app.route('/')
def index():
    
    return render_template('index.html')

@app.route('/flights')
def flights():
    return render_template('flight_booking.html')

@app.route('/trains')
def trains():
    """Renders the dedicated train and cab booking page."""
    return render_template('train_cab_booking.html')

@app.route('/activities')
def activities():
    """Renders the dedicated activity booking page."""
    return render_template('activity_booking.html')



@app.route('/signup', methods=['GET', 'POST'])
def signup():
    msg = ""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if password == confirm_password:
            try:
                
                conn = sql.connect(host='localhost', port=3306, user='root', password='', database='app')
                cursor = conn.cursor()
                
                query = "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)"
                cursor.execute(query, (username, email, password))
                conn.commit()
                cursor.close()
                conn.close()
                return redirect(url_for('login'))
            except Exception as e:
                msg = f"Database error: {e}"
        else:
            msg = "⚠️ Password and Confirm Password do not match."
    return render_template('signup.html', msg=msg)



@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        try:
            
            conn = sql.connect(host='localhost', port=3306, user='root', password='', database='app')
            cursor = conn.cursor()
            query = "SELECT id, username FROM users WHERE email = %s AND password = %s"
            cursor.execute(query, (email, password))
            user = cursor.fetchone()
            cursor.close()
            conn.close()

            if user:
                
                session['user_id'] = user[0] 
                session['username'] = user[1]
                return redirect(url_for('index'))
            else:
                msg = "Invalid email or password"
        except Exception as e:
            msg = f"Database error: {e}"

    return render_template('login.html', msg=msg)

@app.route('/my_bookings')
def my_bookings():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    conn = sql.connect(host='localhost', port=3306, user='root', password='', database='app')
    cursor = conn.cursor()
    cursor.execute("SELECT booking_type, details, created_at FROM bookings WHERE user_id = %s ORDER BY created_at DESC", (user_id,))
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('my_bookings.html', bookings=data, username=session.get('username'))

@app.route('/book', methods=['POST'])
def book_item():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    booking_type = request.form.get('type')
    details = request.form.get('details')
    user_id = session['user_id']

    try:
        conn = sql.connect(host='localhost', port=3306, user='root', password='', database='app')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO bookings (user_id, booking_type, details) VALUES (%s, %s, %s)",
                       (user_id, booking_type, details))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('my_bookings'))
    except Exception as e:
        return f"Database error: {e}"



@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    return redirect(url_for('index'))
@app.route('/book_activity', methods=['GET', 'POST'])
def book_activity():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        user_id = session['user_id']
        activity_name = request.form.get('activity_name')
        date = request.form.get('date')
        travelers = request.form.get('travelers')
        notes = request.form.get('notes')

        details = f"Activity: {activity_name}, Date: {date}, Travelers: {travelers}, Notes: {notes}"

        conn = sql.connect(host='localhost', port=3306, user='root', password='', database='app')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO bookings (user_id, booking_type, details) VALUES (%s, %s, %s)",
                       (user_id, 'Activity', details))
        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for('my_bookings'))

    activity = request.args.get('activity', '')
    return render_template('activity_form.html', activity=activity, username=session.get('username'))



if __name__ == '__main__':
    print("Starting 'Adventure Crew' Flask application...")
    app.run(host="localhost",port=5001,debug=True)
