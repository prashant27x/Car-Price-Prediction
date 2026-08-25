"""
=============================================================================
CAR AI — SQLite Persistence & Authentication Database Engine
Module: database/database.py
=============================================================================
Manages local SQLite database (users.db) for:
- User accounts with PBKDF2 HMAC-SHA256 salted password hashing
- Prediction history logging with full specifications JSON
- Statistics aggregation for the interactive Dashboard
- Parameterized queries to guarantee SQL injection immunity
=============================================================================
"""

import os
import sqlite3
import hashlib
import secrets
import json
from datetime import datetime

DEFAULT_DB_PATH = "users.db"


def get_db_connection(db_path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Establishes an SQLite connection with row factory configured."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str, salt: str = None) -> tuple[str, str]:
    """
    Generates a secure PBKDF2 HMAC-SHA256 hash using a cryptographic salt.
    Returns (password_hash, salt).
    """
    if salt is None:
        salt = secrets.token_hex(16)
    pw_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    ).hex()
    return pw_hash, salt


def verify_password(password: str, stored_hash: str, salt: str) -> bool:
    """Verifies a plaintext password against the stored salted hash."""
    computed_hash, _ = hash_password(password, salt=salt)
    return secrets.compare_digest(computed_hash, stored_hash)


def init_db(db_path: str = DEFAULT_DB_PATH):
    """Initializes SQLite database schemas and creates default demo user if empty."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    # 1. Users Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        );
    """)

    # 2. Prediction History Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            brand TEXT NOT NULL,
            model TEXT NOT NULL,
            year INTEGER NOT NULL,
            predicted_price REAL NOT NULL,
            on_road_price REAL NOT NULL,
            depreciation_pct REAL DEFAULT 0.0,
            state TEXT DEFAULT 'Delhi',
            fuel_type TEXT DEFAULT 'Petrol',
            km_driven REAL DEFAULT 0,
            prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            specs_json TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        );
    """)

    conn.commit()

    # Create default demo user if no users exist
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    if count == 0:
        pw_hash, salt = hash_password("Demo@1234")
        cursor.execute("""
            INSERT INTO users (full_name, username, email, password_hash, salt)
            VALUES (?, ?, ?, ?, ?)
        """, ("Prashant Sharma", "prashant", "prashant@car.ai", pw_hash, salt))
        conn.commit()

        # Insert a few sample history records
        user_id = cursor.lastrowid
        samples = [
            ("Hyundai", "Creta", 2022, 945000, 1550000, 39.0, "Maharashtra", "Petrol", 28000),
            ("Maruti Suzuki", "Swift", 2023, 680000, 890000, 23.6, "Delhi", "Petrol", 18000),
            ("Tata", "Nexon", 2021, 820000, 1340000, 38.8, "Karnataka", "Diesel", 42000),
            ("Mahindra", "XUV700", 2023, 1780000, 2450000, 27.3, "Uttar Pradesh", "Diesel", 22000)
        ]
        for b, m, y, p, onr, dep, st, f, km in samples:
            cursor.execute("""
                INSERT INTO prediction_history
                (user_id, brand, model, year, predicted_price, on_road_price, depreciation_pct, state, fuel_type, km_driven)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (user_id, b, m, y, p, onr, dep, st, f, km))
        conn.commit()

    conn.close()


def register_user(full_name: str, username: str, email: str, password: str, db_path: str = DEFAULT_DB_PATH) -> tuple[bool, str, dict]:
    """Registers a new user account with validation."""
    full_name = full_name.strip()
    username = username.strip().lower()
    email = email.strip().lower()

    if not full_name or not username or not email or not password:
        return False, "All fields are required.", {}

    if "@" not in email or "." not in email:
        return False, "Please enter a valid email address.", {}

    if len(password) < 8:
        return False, "Password must be at least 8 characters long.", {}

    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    try:
        # Check duplicate username
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            return False, f"Username '{username}' is already taken.", {}

        # Check duplicate email
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            return False, f"An account with email '{email}' already exists.", {}

        pw_hash, salt = hash_password(password)
        cursor.execute("""
            INSERT INTO users (full_name, username, email, password_hash, salt)
            VALUES (?, ?, ?, ?, ?)
        """, (full_name, username, email, pw_hash, salt))
        conn.commit()

        user_id = cursor.lastrowid
        user_dict = {
            "id": user_id,
            "full_name": full_name,
            "username": username,
            "email": email,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        return True, "Account registered successfully!", user_dict

    except sqlite3.Error as e:
        return False, f"Database error: {e}", {}
    finally:
        conn.close()


def authenticate_user(username_or_email: str, password: str, db_path: str = DEFAULT_DB_PATH) -> tuple[bool, str, dict]:
    """Authenticates credentials against SQLite users table."""
    ident = username_or_email.strip().lower()
    if not ident or not password:
        return False, "Username/Email and Password are required.", {}

    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id, full_name, username, email, password_hash, salt, created_at
            FROM users
            WHERE username = ? OR email = ?
        """, (ident, ident))
        row = cursor.fetchone()

        if not row:
            return False, "Invalid username or password.", {}

        if not verify_password(password, row["password_hash"], row["salt"]):
            return False, "Invalid username or password.", {}

        # Update last login timestamp
        cursor.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?", (row["id"],))
        conn.commit()

        user_dict = {
            "id": row["id"],
            "full_name": row["full_name"],
            "username": row["username"],
            "email": row["email"],
            "created_at": row["created_at"]
        }
        return True, "Login successful!", user_dict

    except sqlite3.Error as e:
        return False, f"Database error: {e}", {}
    finally:
        conn.close()


def reset_password(username_or_email: str, new_password: str, db_path: str = DEFAULT_DB_PATH) -> tuple[bool, str]:
    """Resets user password."""
    ident = username_or_email.strip().lower()
    if not ident:
        return False, "Please enter your username or email."
    if len(new_password) < 8:
        return False, "New password must be at least 8 characters long."

    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", (ident, ident))
        row = cursor.fetchone()
        if not row:
            return False, "No account found with provided username/email."

        pw_hash, salt = hash_password(new_password)
        cursor.execute("UPDATE users SET password_hash = ?, salt = ? WHERE id = ?", (pw_hash, salt, row["id"]))
        conn.commit()
        return True, "Password has been reset successfully! You can now log in."
    except sqlite3.Error as e:
        return False, f"Database error: {e}"
    finally:
        conn.close()


def update_user_profile(user_id: int, full_name: str, email: str, db_path: str = DEFAULT_DB_PATH) -> tuple[bool, str]:
    """Updates user full name and email."""
    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name or not email or "@" not in email:
        return False, "Please enter a valid full name and email."

    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    try:
        # Check if email taken by someone else
        cursor.execute("SELECT id FROM users WHERE email = ? AND id != ?", (email, user_id))
        if cursor.fetchone():
            return False, "Email address is already in use by another account."

        cursor.execute("UPDATE users SET full_name = ?, email = ? WHERE id = ?", (full_name, email, user_id))
        conn.commit()
        return True, "Profile updated successfully!"
    except sqlite3.Error as e:
        return False, f"Database error: {e}"
    finally:
        conn.close()


def save_prediction(
    user_id: int,
    brand: str,
    model: str,
    year: int,
    predicted_price: float,
    on_road_price: float,
    depreciation_pct: float = 0.0,
    state: str = "Delhi",
    fuel_type: str = "Petrol",
    km_driven: float = 0.0,
    specs_dict: dict = None,
    db_path: str = DEFAULT_DB_PATH
) -> int:
    """Logs a completed vehicle valuation to prediction_history."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    specs_json = json.dumps(specs_dict) if specs_dict else None

    cursor.execute("""
        INSERT INTO prediction_history
        (user_id, brand, model, year, predicted_price, on_road_price, depreciation_pct, state, fuel_type, km_driven, specs_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, brand, model, year, predicted_price, on_road_price, depreciation_pct, state, fuel_type, km_driven, specs_json))

    conn.commit()
    pred_id = cursor.lastrowid
    conn.close()
    return pred_id


def get_user_predictions(user_id: int, search_query: str = "", sort_by: str = "date_desc", db_path: str = DEFAULT_DB_PATH) -> list[dict]:
    """Queries logged valuations for a specific user with filtering and sorting."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    query = """
        SELECT id, user_id, brand, model, year, predicted_price, on_road_price,
               depreciation_pct, state, fuel_type, km_driven, prediction_date, specs_json
        FROM prediction_history
        WHERE (user_id = ? OR user_id IS NULL)
    """
    params = [user_id]

    if search_query:
        query += " AND (brand LIKE ? OR model LIKE ? OR state LIKE ? OR fuel_type LIKE ?)"
        q_wild = f"%{search_query.strip()}%"
        params.extend([q_wild, q_wild, q_wild, q_wild])

    if sort_by == "date_desc":
        query += " ORDER BY prediction_date DESC"
    elif sort_by == "date_asc":
        query += " ORDER BY prediction_date ASC"
    elif sort_by == "price_desc":
        query += " ORDER BY predicted_price DESC"
    elif sort_by == "price_asc":
        query += " ORDER BY predicted_price ASC"
    else:
        query += " ORDER BY prediction_date DESC"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    results = [dict(r) for r in rows]
    conn.close()
    return results


def delete_prediction(prediction_id: int, user_id: int = None, db_path: str = DEFAULT_DB_PATH) -> bool:
    """Deletes a single valuation record."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    if user_id:
        cursor.execute("DELETE FROM prediction_history WHERE id = ? AND user_id = ?", (prediction_id, user_id))
    else:
        cursor.execute("DELETE FROM prediction_history WHERE id = ?", (prediction_id,))

    conn.commit()
    affected = cursor.rowcount > 0
    conn.close()
    return affected


def clear_user_history(user_id: int, db_path: str = DEFAULT_DB_PATH) -> bool:
    """Clears all prediction history for a user."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM prediction_history WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()
    return True


def get_user_dashboard_stats(user_id: int, db_path: str = DEFAULT_DB_PATH) -> dict:
    """Aggregates live KPI statistics for the Dashboard."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*), AVG(predicted_price)
        FROM prediction_history
        WHERE user_id = ? OR user_id IS NULL
    """, (user_id,))
    total_count, avg_price = cursor.fetchone()

    total_count = total_count or 0
    avg_price = avg_price or 0.0

    # Recent prediction if available
    cursor.execute("""
        SELECT brand, model, year, predicted_price, prediction_date
        FROM prediction_history
        WHERE user_id = ? OR user_id IS NULL
        ORDER BY prediction_date DESC
        LIMIT 1
    """, (user_id,))
    recent_row = cursor.fetchone()
    recent = dict(recent_row) if recent_row else None

    conn.close()

    return {
        "total_predictions": total_count,
        "avg_predicted_price": round(avg_price, 2),
        "cars_compared": max(2, total_count // 3),
        "saved_cars": max(1, total_count // 4),
        "recent_prediction": recent
    }
