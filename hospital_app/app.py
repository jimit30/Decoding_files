from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# ---------------- DATABASE ----------------
def get_db():
    return sqlite3.connect("hospital.db")

def init_db():
    db = get_db()
    cur = db.cursor() 

    cur.execute("""
    CREATE TABLE IF NOT EXISTS doctors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS slots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_id INTEGER,
        date TEXT,
        time TEXT,
        available INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_id INTEGER,
        date TEXT
    )
    """)

    cur.execute("SELECT COUNT(*) FROM doctors")
    if cur.fetchone()[0] == 0:
        doctors = [
            ("Dr. Sharma",),
            ("Dr. Mehta",),
            ("Dr. oza",),
            ("Dr. Patel",)
        ]
        cur.executemany("INSERT INTO doctors (name) VALUES (?)", doctors)

        for doc_id in range(1, 5):
            for time in ["10:00 AM", "12:00 PM", "03:00 PM"]:
                cur.execute(
                    "INSERT INTO slots (doctor_id, date, time, available) VALUES (?,?,?,1)",
                    (doc_id, "2026-02-10", time)
                )

    db.commit()
    db.close()

# ---------------- ROUTES ----------------
@app.route("/")
def index():
    db = get_db()
    cur = db.cursor()

    cur.execute("""
    SELECT slots.id, doctors.name, slots.date, slots.time
    FROM slots
    JOIN doctors ON doctors.id = slots.doctor_id
    WHERE slots.available = 1
    ORDER BY doctors.name
    """)

    slots = cur.fetchall()
    db.close()
    return render_template("index.html", slots=slots)

@app.route("/book", methods=["POST"])
def book():
    slot_id = request.form["slot_id"]

    db = get_db()
    cur = db.cursor()

    cur.execute("SELECT doctor_id, date FROM slots WHERE id=? AND available=1", (slot_id,))
    result = cur.fetchone()

    if result:
        doctor_id, date = result
        cur.execute("UPDATE slots SET available=0 WHERE id=?", (slot_id,))
        cur.execute("INSERT INTO appointments (doctor_id, date) VALUES (?,?)", (doctor_id, date))
        db.commit()

    db.close()
    return redirect(url_for("index"))

@app.route("/chart")
def chart():
    db = get_db()
    cur = db.cursor()

    cur.execute("""
    SELECT doctors.name, COUNT(appointments.id)
    FROM doctors
    LEFT JOIN appointments ON doctors.id = appointments.doctor_id
    GROUP BY doctors.name
    """)

    data = cur.fetchall()
    db.close()
    return render_template("chart.html", data=data)

# ---------------- RUN ----------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
 
