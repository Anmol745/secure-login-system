from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import random
import smtplib
import os
from email.mime.text import MIMEText
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv

# ================= LOAD ENV =================
load_dotenv()

# ================= APP SETUP =================
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

bcrypt = Bcrypt(app)

# ================= EMAIL CONFIG =================
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")

# ================= DATABASE =================
DB_NAME = "users.db"


def get_db():
    return sqlite3.connect(DB_NAME)


# ================= EMAIL FUNCTION =================
def send_email(to_email, subject, message):
    msg = MIMEText(message)
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = to_email

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(SENDER_EMAIL, APP_PASSWORD)
    server.send_message(msg)
    server.quit()


# ================= HOME =================
@app.route("/")
def home():
    return render_template("home.html")


# ================= REGISTER =================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = bcrypt.generate_password_hash(
            request.form["password"]
        ).decode("utf-8")

        conn = get_db()
        cur = conn.cursor()

        try:
            cur.execute(
                "INSERT INTO users (email, password) VALUES (?, ?)",
                (email, password),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            return "User already exists"
        finally:
            conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")


# ================= LOGIN =================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT password FROM users WHERE email=?", (email,))
        user = cur.fetchone()
        conn.close()

        if user and bcrypt.check_password_hash(user[0], password):
            otp = str(random.randint(100000, 999999))
            session["otp"] = otp
            session["email"] = email

            send_email(email, "Login OTP", f"Your OTP is: {otp}")

            return redirect(url_for("otp"))

        return "Invalid login credentials"

    return render_template("login.html")


# ================= OTP =================
@app.route("/otp", methods=["GET", "POST"])
def otp():
    if request.method == "POST":
        if request.form["otp"] == session.get("otp"):
            return redirect(url_for("dashboard"))
        return "Invalid OTP"

    return render_template("otp.html")


# ================= DASHBOARD =================
@app.route("/dashboard")
def dashboard():
    if "email" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html")


# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# ================= FORGOT PASSWORD =================
@app.route("/forgot", methods=["GET", "POST"])
def forgot():
    if request.method == "POST":
        email = request.form["email"]
        token = str(random.randint(100000, 999999))

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "UPDATE users SET reset_token=? WHERE email=?",
            (token, email),
        )
        conn.commit()
        conn.close()

        reset_link = f"http://127.0.0.1:5000/reset/{token}"
        send_email(
            email,
            "Password Reset",
            f"Click here to reset your password:\n{reset_link}",
        )

        return "Reset link sent to your email"

    return render_template("forgot.html")


# ================= RESET PASSWORD =================
@app.route("/reset/<token>", methods=["GET", "POST"])
def reset(token):
    if request.method == "POST":
        new_password = bcrypt.generate_password_hash(
            request.form["password"]
        ).decode("utf-8")

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "UPDATE users SET password=?, reset_token=NULL WHERE reset_token=?",
            (new_password, token),
        )
        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    return render_template("reset.html")


# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)
