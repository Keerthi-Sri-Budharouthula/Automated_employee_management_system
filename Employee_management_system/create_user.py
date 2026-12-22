
import sqlite3
from pathlib import Path
from getpass import getpass
from werkzeug.security import generate_password_hash


DB_PATH = Path("data/users.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def create_table():

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)


def create_user():

    username = input("Enter username: ").strip()
    password = getpass("Enter password: ")

    role = input(
        "Enter role (Admin/HR Manager/Payroll Manager/Viewer): "
    ).strip()

    allowed_roles = [
        "Admin",
        "HR Manager",
        "Payroll Manager",
        "Viewer"
    ]

    if not username or not password:
        print("Username and password are required.")
        return

    if role not in allowed_roles:
        print("Invalid role.")
        return

    hashed_password = generate_password_hash(password)

    try:

        with sqlite3.connect(DB_PATH) as conn:

            conn.execute(
                """
                INSERT INTO users
                (username, password_hash, role)
                VALUES (?, ?, ?)
                """,
                (username, hashed_password, role)
            )

        print("User created successfully!")

    except sqlite3.IntegrityError:

        print("Username already exists.")


if __name__ == "__main__":
    create_table()
    create_user()
