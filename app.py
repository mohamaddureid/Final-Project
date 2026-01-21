from flask import Flask, render_template, request, redirect, url_for, flash
import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = "dev"  # ok for development

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "final_project_db"),
    )

@app.get("/")
def home():
    return render_template("home.html")

@app.get("/form")
def user_form():
    return render_template("form.html")

@app.post("/submit")
def submit_form():
    first = request.form.get("first_name", "").strip()
    last = request.form.get("last_name", "").strip()
    full_name = f"{first} {last}".strip()

    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()
    gender = request.form.get("gender", "").strip()
    date_of_birth = request.form.get("date_of_birth", "").strip()

    address1 = request.form.get("address_line1", "").strip()
    address2 = request.form.get("address_line2", "").strip()
    address = f"{address1}, {address2}".strip().strip(",")

    city = request.form.get("city", "").strip()
    state = request.form.get("state", "").strip()
    country = request.form.get("country", "").strip()

    if any(not x for x in [full_name, email, phone, gender, date_of_birth, address, city, state, country]):
        flash("All fields are required. Please fill everything.", "danger")
        return redirect(url_for("user_form"))

    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO users
            (full_name, email, phone, address, city, state, country, gender, date_of_birth)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (full_name, email, phone, address, city, state, country, gender, date_of_birth),
        )
        conn.commit()
        cur.close()
        conn.close()

        flash("Saved successfully!", "success")
        return redirect(url_for("users"))

    except Error as e:
        flash(f"MySQL error: {e}", "danger")
        return redirect(url_for("user_form"))

@app.get("/users")
def users():
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users ORDER BY id DESC")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return render_template("users.html", users=rows)
    except Error as e:
        return f"<h3>Database error:</h3><pre>{e}</pre>", 500

if __name__ == "__main__":
    app.run(debug=True)