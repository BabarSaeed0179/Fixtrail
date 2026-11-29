# important libraries sqlite3 and bcrypt are imported to handle database operations and password hashing, respectively. The Path class from pathlib is used to manage file paths in a platform independent way.

import sqlite3
from pathlib import Path

import bcrypt

# I keep the database beside this file so launching from another folder uses the same data.
DATABASE_NAME = str(Path(__file__).resolve().with_name("troubleshooting.db"))
# I keep weights within SQLite's signed integer range.
MAX_SQLITE_INTEGER = 9_223_372_036_854_775_807

# I open the local SQLite database and return a connection to it.
def get_connection():
    return sqlite3.connect(DATABASE_NAME)

#  I created the local tables and the development admin account.
def initialize_database():
    connection = get_connection()
    try:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )"""
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL,
                category TEXT NOT NULL,
                diagnosis TEXT NOT NULL,
                confidence REAL NOT NULL,
                solution TEXT NOT NULL,
                created_at TEXT NOT NULL,
                outcome TEXT NOT NULL DEFAULT 'Not recorded'
            )"""
        )
        # I keep added questions and their matching fixes in one small table.
        connection.execute(
            """CREATE TABLE IF NOT EXISTS custom_rules (
                id INTEGER PRIMARY KEY,
                category TEXT NOT NULL,
                question TEXT NOT NULL,
                expected_answer TEXT NOT NULL,
                diagnosis TEXT NOT NULL,
                weight INTEGER NOT NULL,
                solution TEXT NOT NULL
            )"""
        )
        columns = [row[1] for row in connection.execute("PRAGMA table_info(history)")]
        if "outcome" not in columns:
            connection.execute(
                "ALTER TABLE history ADD COLUMN outcome TEXT NOT NULL "
                "DEFAULT 'Not recorded'"
            )

        # I create this administrator for development and testing only.
        admin = connection.execute(
            "SELECT id FROM users WHERE username = ?", ("admin",)
        ).fetchone()
        if admin is None:
            # I hash the demo password before saving the admin account.
            password_hash = bcrypt.hashpw(
                b"Admin123!", bcrypt.gensalt()
            ).decode("utf-8")
            connection.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                ("admin", password_hash, "admin"),
            )
        connection.commit()
    finally:
        connection.close()

# I check registration details and save a hashed password.
def register_user(username, password):
    username = username.strip()
    if not username:
        return False, "Username cannot be empty."
    if not password:
        return False, "Password cannot be empty."

    # I check bcrypt's byte limit so a long password cannot fail unexpectedly.
    password_bytes = password.encode("utf-8")
    if len(password_bytes) > 72:
        return False, "Password must be 72 UTF-8 bytes or fewer."

    # I hash the password before saving it, so I never store plain text.
    password_hash = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    connection = get_connection()
    try:
        connection.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (username, password_hash.decode("utf-8"), "user"),
        )
        connection.commit()
        return True, "Account created successfully. You can now log in."
    except sqlite3.IntegrityError:
        return False, "That username is already registered."
    finally:
        connection.close()

#  I compare the login password with its hash and return the role.
def authenticate_user(username, password):
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT username, password, role FROM users WHERE username = ?",
            (username.strip(),),
        ).fetchone()
    finally:
        connection.close()

    if row is None:
        return None
    try:
        # I compare the typed password with the saved bcrypt hash.
        password_matches = bcrypt.checkpw(
            password.encode("utf-8"), row[1].encode("utf-8")
        )
    except (ValueError, TypeError):
        return None
    return (row[0], row[2]) if password_matches else None

#  I save each completed troubleshooting session.
def save_history(username, category, diagnosis, confidence, solution, outcome):
    connection = get_connection()
    try:
        connection.execute(
            """INSERT INTO history
               (username, category, diagnosis, confidence, solution, created_at, outcome)
               VALUES (?, ?, ?, ?, ?, datetime('now', 'localtime'), ?)""",
            (username, category, diagnosis, confidence, solution, outcome),
        )
        connection.commit()
    finally:
        connection.close()

#  I fetch only the signed-in user's history, newest first.
def get_user_history(username):
    connection = get_connection()
    try:
        return connection.execute(
            """SELECT created_at, category, diagnosis, confidence, solution, outcome
               FROM history WHERE username = ?
               ORDER BY created_at DESC, id DESC""",
            (username,),
        ).fetchall()
    finally:
        connection.close()

#  I count registered users and saved troubleshooting sessions.
def get_admin_statistics():
    connection = get_connection()
    try:
        users = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        sessions = connection.execute("SELECT COUNT(*) FROM history").fetchone()[0]
        return users, sessions
    finally:
        connection.close()


#  I save administrator-added questions and their matching rules.
def add_custom_rule(category, question, expected_answer, diagnosis, weight, solution):
    # I reject weights SQLite cannot store before opening a connection.
    if not isinstance(weight, int) or isinstance(weight, bool):
        raise ValueError("Decision weight must be a whole number.")
    if weight < 1 or weight > MAX_SQLITE_INTEGER:
        raise ValueError("Decision weight is outside SQLite's supported range.")

    connection = get_connection()
    try:
        connection.execute(
            """INSERT INTO custom_rules
               (category, question, expected_answer, diagnosis, weight, solution)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (category, question, expected_answer, diagnosis, weight, solution),
        )
        connection.commit()
    finally:
        connection.close()

#  I load a category's added questions in the order I saved them.
def get_custom_rules(category):
    connection = get_connection()
    try:
        rows = connection.execute(
            """SELECT question, expected_answer, diagnosis, weight, solution
               FROM custom_rules WHERE category = ? ORDER BY id""",
            (category,),
        ).fetchall()
        return [
            {
                "question": row[0],
                "expected_answer": row[1],
                "diagnosis": row[2],
                "weight": row[3],
                "solution": row[4],
            }
            for row in rows
        ]
    finally:
        connection.close()


    
