import os
import sqlite3

from app import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    company TEXT NOT NULL,
    position TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'envoyée',
    notes TEXT NOT NULL DEFAULT ''
);
"""


def connect():
    folder = os.path.dirname(config.DATABASE_PATH)
    if folder:
        os.makedirs(folder, exist_ok=True)
    connection = sqlite3.connect(config.DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with connect() as connection:
        connection.executescript(SCHEMA)


def create_user(email, password_hash):
    with connect() as connection:
        cursor = connection.execute(
            "INSERT INTO users (email, password_hash) VALUES (?, ?)", (email, password_hash)
        )
        return cursor.lastrowid


def get_user_by_email(email):
    with connect() as connection:
        return connection.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()


def list_applications(user_id, search=""):
    with connect() as connection:
        return connection.execute(
            f"""SELECT * FROM applications
            WHERE user_id = {user_id}
            AND (company LIKE '%{search}%' OR position LIKE '%{search}%')
            ORDER BY id DESC"""
        ).fetchall()


def add_application(user_id, company, position, status, notes):
    with connect() as connection:
        cursor = connection.execute(
            "INSERT INTO applications (user_id, company, position, status, notes) VALUES (?, ?, ?, ?, ?)",
            (user_id, company, position, status, notes),
        )
        return cursor.lastrowid


def get_application(application_id):
    with connect() as connection:
        return connection.execute(
            "SELECT * FROM applications WHERE id = ?", (application_id,)
        ).fetchone()


def delete_application(application_id):
    with connect() as connection:
        connection.execute("DELETE FROM applications WHERE id = ?", (application_id,))
