from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3, hashlib, os

app = Flask(__name__)
app.secret_key = 'bidmas-detective-2024-secret'
DB = os.path.join(os.path.dirname(__file__), 'game.db')

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        conn.execute('''CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT NOT NULL,
            score INTEGER NOT NULL,
            bidmas_correct INTEGER NOT NULL,
            cyber_correct INTEGER NOT NULL,
            difficulty TEXT NOT NULL,
            badge INTEGER DEFAULT 0,
            played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )''')

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('game'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        with get_db() as conn:
            user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        if user and user['password'] == hash_pw(password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('game'))
        return render_template('login.html', error='Incorrect username or password.')
    return render_template('login.html')

@app.route('/register', methods=['POST'])
def register():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')
    confirm  = request.form.get('confirm', '')
    if len(username) < 3:
        return render_template('login.html', reg_error='Username must be at least 3 characters.', show_reg=True)
    if len(password) < 6:
        return render_template('login.html', reg_error='Password must be at least 6 characters.', show_reg=True)
    if password != confirm:
        return render_template('login.html', reg_error='Passwords do not match.', show_reg=True)
    try:
        with get_db() as conn:
            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hash_pw(password)))
        return render_template('login.html', success='Account created! You can now log in.')
    except sqlite3.IntegrityError:
        return render_template('login.html', reg_error='Username already taken.', show_reg=True)

@app.route('/game')
def game():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    with get_db() as conn:
        best  = conn.execute('SELECT MAX(score) as b FROM scores WHERE user_id=?', (session['user_id'],)).fetchone()
        plays = conn.execute('SELECT COUNT(*) as c FROM scores WHERE user_id=?', (session['user_id'],)).fetchone()
    return render_template('game.html',
        username=session['username'],
        best_score=best['b'] or 0,
        total_plays=plays['c'])

@app.route('/save_score', methods=['POST'])
def save_score():
    if 'user_id' not in session:
        return jsonify({'error': 'not logged in'}), 401
    data  = request.get_json()
    badge = 1 if (data.get('score', 0) >= 500 and data.get('cyber_correct', 0) >= 2) else 0
    with get_db() as conn:
        conn.execute('''INSERT INTO scores
            (user_id, username, score, bidmas_correct, cyber_correct, difficulty, badge)
            VALUES (?, ?, ?, ?, ?, ?, ?)''',
            (session['user_id'], session['username'],
             data.get('score', 0), data.get('bidmas_correct', 0),
             data.get('cyber_correct', 0), data.get('difficulty', 'easy'), badge))
    return jsonify({'ok': True, 'badge': badge})

@app.route('/leaderboard')
def leaderboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    with get_db() as conn:
        top  = conn.execute('''SELECT username, MAX(score) as best, COUNT(*) as plays, SUM(badge) as badges
            FROM scores GROUP BY user_id ORDER BY best DESC LIMIT 20''').fetchall()
        mine = conn.execute('''SELECT score, bidmas_correct, cyber_correct, difficulty, badge, played_at
            FROM scores WHERE user_id=? ORDER BY played_at DESC LIMIT 5''', (session['user_id'],)).fetchall()
    return render_template('leaderboard.html', top=top, mine=mine, username=session['username'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    print("\n" + "="*45)
    print("  BIDMAS Detective: Code Breaker")
    print("  Open: http://127.0.0.1:5000")
    print("="*45 + "\n")
    app.run(debug=True, port=5000)
