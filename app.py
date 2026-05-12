from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'secret123'

# DATABASE CONNECTION
conn = sqlite3.connect('database.db', check_same_thread=False)
cur = conn.cursor()

# CREATE TABLE
cur.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT,
    resume TEXT
)
''')

conn.commit()

# HOME PAGE
@app.route('/')
def home():
    return render_template('index.html')

# REGISTER
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        cur.execute(
            'INSERT INTO users(username, password) VALUES (?, ?)',
            (username, password)
        )

        conn.commit()

        return redirect('/login')

    return render_template('register.html')

# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        cur.execute(
            'SELECT * FROM users WHERE username=? AND password=?',
            (username, password)
        )

        user = cur.fetchone()

        if user:
            session['user'] = username
            return redirect('/dashboard')

    return render_template('login.html')

# DASHBOARD
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():

    score = None

    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':

        resume = request.form['resume']

        keywords = ['python', 'flask', 'sql', 'html', 'css']

        score = 0

        for word in keywords:
            if word.lower() in resume.lower():
                score += 20

        cur.execute(
            'UPDATE users SET resume=? WHERE username=?',
            (resume, session['user'])
        )

        conn.commit()

    return render_template('dashboard.html', score=score)

# LOGOUT
@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)