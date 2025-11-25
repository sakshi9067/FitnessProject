from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime
import mysql.connector

app = Flask(__name__, static_folder='static')

# ⚙️ MySQL configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '90676552',
    'database': 'fitness_db'
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

# ✅ Initialize database and table (runs automatically)
def init_db():
    db = mysql.connector.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password']
    )
    cursor = db.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS fitness_db")
    db.commit()
    db.close()

    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS workouts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            date DATE NOT NULL,
            activity VARCHAR(255) NOT NULL,
            duration INT NOT NULL,
            calories INT NOT NULL,
            notes TEXT
        )
    """)
    db.commit()
    db.close()


# ---------------------------
# 🟦 HOME (Workout History)
# ---------------------------
@app.route('/')
def index():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM workouts ORDER BY date DESC, id DESC")
    workouts = cursor.fetchall()
    db.close()
    return render_template('index.html', workouts=workouts)


# ---------------------------
# ➕ Add Workout
# ---------------------------
@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        date = request.form.get('date') or datetime.now().strftime('%Y-%m-%d')
        activity = request.form['activity']
        duration = int(request.form.get('duration', 0))
        calories = int(request.form.get('calories', 0))
        notes = request.form.get('notes', '')

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            INSERT INTO workouts (date, activity, duration, calories, notes)
            VALUES (%s, %s, %s, %s, %s)
        """, (date, activity, duration, calories, notes))
        db.commit()
        db.close()

        return redirect(url_for('index'))

    return render_template('log.html')


# ---------------------------
# 📊 Stats Page (Charts)
# ---------------------------
@app.route('/stats')
def stats():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT date,
               SUM(duration) AS total_minutes,
               SUM(calories) AS total_calories
        FROM workouts
        GROUP BY date
        ORDER BY date ASC
    """)
    rows = cursor.fetchall()
    db.close()

    dates = [r['date'].strftime('%Y-%m-%d') for r in rows]
    minutes = [r['total_minutes'] for r in rows]
    calories = [r['total_calories'] for r in rows]

    return render_template('stats.html', dates=dates, minutes=minutes, calories=calories)


# ---------------------------
# 📈 DASHBOARD (Progress Rings + Cards + Graphs)
# ---------------------------
@app.route('/dashboard')
def dashboard():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Total Values
    cursor.execute("""
        SELECT 
            COUNT(*) AS total_workouts,
            SUM(duration) AS total_minutes,
            SUM(calories) AS total_calories
        FROM workouts
    """)
    totals = cursor.fetchone()

    # Latest 7 days stats (small graph)
    cursor.execute("""
        SELECT date, SUM(duration) AS mins
        FROM workouts
        GROUP BY date
        ORDER BY date DESC
        LIMIT 7
    """)
    weekly = cursor.fetchall()

    # Recent workouts list
    cursor.execute("""
        SELECT * FROM workouts
        ORDER BY date DESC, id DESC
        LIMIT 5
    """)
    recent = cursor.fetchall()

    db.close()

    # Prepare graph data
    weekly_dates = [w['date'].strftime('%Y-%m-%d') for w in weekly][::-1]
    weekly_minutes = [w['mins'] for w in weekly][::-1]

    return render_template(
        "dashboard.html",
        totals=totals,
        recent=recent,
        weekly_dates=weekly_dates,
        weekly_minutes=weekly_minutes
    )


# ---------------------------
# ❌ Delete Workout
# ---------------------------
@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM workouts WHERE id = %s", (id,))
    db.commit()
    db.close()
    return redirect(url_for('index'))


# ---------------------------
# ▶️ Run Server
# ---------------------------
if __name__ == '__main__':
    init_db()
    app.run(debug=True)
