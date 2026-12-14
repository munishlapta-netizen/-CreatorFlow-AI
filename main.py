from flask import (
    Flask, render_template, request,
    redirect, url_for, session, abort
)
from functools import wraps
import os
import hmac

app = Flask(__name__)

# Security settings
app.secret_key = os.environ.get("SECRET_KEY")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

def credentials_ready():
    return all([
        app.secret_key,
        os.environ.get("ADMIN_USERNAME"),
        os.environ.get("ADMIN_PASSWORD")
    ])

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if not credentials_ready():
        abort(503, description="Admin login is not configured.")

    if session.get("admin_logged_in"):
        return redirect(url_for("dashboard"))

    error = None

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        correct_username = os.environ["ADMIN_USERNAME"]
        correct_password = os.environ["ADMIN_PASSWORD"]

        if (
            hmac.compare_digest(username, correct_username)
            and hmac.compare_digest(password, correct_password)
        ):
            session.clear()
            session["admin_logged_in"] = True
            return redirect(url_for("dashboard"))

        error = "Incorrect username or password."

    return render_template("login.html", error=error)

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")

@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    print("CreatorFlow-AI initialized")
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
