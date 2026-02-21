from flask import Flask, render_template, request, redirect, session
import sqlite3
import pandas as pd
from sklearn.linear_model import LinearRegression
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)

# Strong secret key (auto-generated)
app.secret_key = os.urandom(24)

# ---------------- ML MODEL ----------------

data = {
    "Month": [1, 2, 3, 4, 5, 6],
    "Revenue": [10000, 15000, 20000, 25000, 30000, 35000]
}

df = pd.DataFrame(data)
X = df[["Month"]]
y = df["Revenue"]

model = LinearRegression()
model.fit(X, y)

# ---------------- DATABASE ----------------

def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            email TEXT UNIQUE,
            password TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            month INTEGER,
            last_revenue REAL,
            prediction REAL
        )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- ROUTES ----------------

@app.route("/")
def home():
    if "user_id" in session:
        return redirect("/dashboard")
    return redirect("/login")


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        try:
            conn = sqlite3.connect("database.db")
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username, email, password)
            )
            conn.commit()
            conn.close()
            return redirect("/login")
        except:
            error = "User already exists"

    return render_template("register.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[3], password):
            session["user_id"] = user[0]
            session["username"] = user[1]
            return redirect("/dashboard")
        else:
            error = "Invalid credentials"

    return render_template("login.html", error=error)


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    prediction = None

    if request.method == "POST":
        try:
            month = int(request.form["month"])
            last_revenue = float(request.form["revenue"])

            if month < 1 or last_revenue < 0:
                prediction = None
            else:
                pred = model.predict([[month]])
                prediction = round(pred[0], 2)

                conn = sqlite3.connect("database.db")
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO predictions (user_id, month, last_revenue, prediction) VALUES (?, ?, ?, ?)",
                    (session["user_id"], month, last_revenue, prediction)
                )
                conn.commit()
                conn.close()
        except:
            prediction = None

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT month, last_revenue, prediction FROM predictions WHERE user_id=? ORDER BY id DESC",
        (session["user_id"],)
    )
    history = cursor.fetchall()
    conn.close()

    total_predictions = len(history)

    if total_predictions > 0:
        values = [item[2] for item in history]
        average_prediction = round(sum(values) / total_predictions, 2)
        highest_prediction = max(values)
    else:
        average_prediction = 0
        highest_prediction = 0

    if total_predictions >= 2:
        latest = history[0][2]
        previous = history[1][2]
        growth = round(((latest - previous) / previous) * 100, 2) if previous != 0 else 0
    else:
        growth = 0

    months = [item[0] for item in history][::-1]
    predictions = [item[2] for item in history][::-1]

    return render_template(
        "dashboard.html",
        prediction=prediction,
        history=history,
        username=session["username"],
        months=months,
        predictions=predictions,
        total_predictions=total_predictions,
        average_prediction=average_prediction,
        highest_prediction=highest_prediction,
        growth=growth
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run()