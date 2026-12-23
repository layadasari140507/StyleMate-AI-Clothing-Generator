
import sqlite3
import hashlib
import secrets
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "stylemate.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def connect():
    return sqlite3.connect(DB_PATH)

def initialize_database():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                salt TEXT,
                password_hash TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS clothes(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT,
                category TEXT,
                color TEXT,
                color_hex TEXT,
                occasion TEXT,
                style TEXT,
                image_name TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        """)

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        180000
    ).hex()

def register_user(username, password):
    salt = secrets.token_hex(16)
    hashed = hash_password(password, salt)

    try:
        with connect() as conn:
            conn.execute("""
                INSERT INTO users(username, salt, password_hash)
                VALUES (?, ?, ?)
            """, (username, salt, hashed))

        return True

    except sqlite3.IntegrityError:
        return False

def authenticate_user(username, password):
    with connect() as conn:
        user = conn.execute("""
            SELECT id, username, salt, password_hash
            FROM users WHERE username=?
        """, (username,)).fetchone()

    if user:
        entered_hash = hash_password(password, user[2])

        if secrets.compare_digest(entered_hash, user[3]):
            return {"id": user[0], "username": user[1]}

    return None

def add_clothing(user_id, name, category, color, color_hex,
                 occasion, style, image_name):

    with connect() as conn:
        conn.execute("""
            INSERT INTO clothes(
                user_id, name, category, color, color_hex,
                occasion, style, image_name
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id, name, category, color, color_hex,
            occasion, style, image_name
        ))

def get_wardrobe(user_id):
    with connect() as conn:
        rows = conn.execute("""
            SELECT * FROM clothes WHERE user_id=?
            ORDER BY id DESC
        """, (user_id,)).fetchall()

    return rows

def delete_clothing(user_id, item_id):
    with connect() as conn:
        row = conn.execute("""
            SELECT image_name FROM clothes
            WHERE id=? AND user_id=?
        """, (item_id, user_id)).fetchone()

        if row:
            image_path = (
                Path(__file__).parent / "data" /
                "wardrobe" / str(user_id) / row[0]
            )

            if image_path.exists():
                image_path.unlink()

            conn.execute("""
                DELETE FROM clothes
                WHERE id=? AND user_id=?
            """, (item_id, user_id))
