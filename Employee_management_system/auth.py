
import sqlite3
from pathlib import Path
from functools import wraps
from flask import session, redirect, url_for, flash, abort

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "users.db"


# Get user details from database
def get_user(username):
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        return dict(user) if user else None


# Check whether user is logged in
def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


# Check user role permissions
def role_required(*allowed_roles):
    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            if "user_id" not in session:
                flash("Please login first.", "warning")
                return redirect(url_for("login"))

            if session.get("role") not in allowed_roles:
                abort(403)

            return function(*args, **kwargs)

        return wrapper

    return decorator
