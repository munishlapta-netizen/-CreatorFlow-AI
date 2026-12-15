from flask import (
    Flask, render_template, request,
    redirect, url_for, session, abort
)
from functools import wraps
from werkzeug.utils import secure_filename
import os
import uuid

from headshot_detector import detect_video

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_SAMESITE="Lax",
    MAX_CONTENT_LENGTH=200 * 1024 * 1024
)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"mp4", "mov", "avi", "mkv"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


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


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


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
        import hmac

        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if (
            hmac.compare_digest(
                username, os.environ["ADMIN_USERNAME"]
            )
            and hmac.compare_digest(
                password, os.environ["ADMIN_PASSWORD"]
            )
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


@app.route("/headshot-detection", methods=["POST"])
@login_required
def headshot_detection():

    video = request.files.get("video")

    if not video or video.filename == "":
        return "Please select a video.", 400

    if not allowed_file(video.filename):
        return "Allowed formats: MP4, MOV, AVI, MKV.", 400

    filename = secure_filename(video.filename)

    unique_name = str(uuid.uuid4()) + "_" + filename
    video_path = os.path.join(UPLOAD_FOLDER, unique_name)

    try:
        video.save(video_path)

        results = detect_video(video_path)

        return render_template(
            "results.html",
            results=results,
            video_name=filename
        )

    except Exception as error:
        app.logger.exception("Video analysis failed")
        return (
            "Video analysis failed. Please check the video "
            "and try again. Details: " + str(error),
            500
        )

    finally:
        if os.path.exists(video_path):
            os.remove(video_path)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.errorhandler(413)
def too_large(error):
    return "Video is too large. Maximum size is 200 MB.", 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
