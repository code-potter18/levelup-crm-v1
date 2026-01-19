import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE = os.path.join(BASE_DIR, 'levelup_crm.db')

def get_db_connection():
    conn = sqlite3.connect(DATABASE, check_same_thread=False)
    conn.row_factory = sqlite3.Row

    # SQLite best practices
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")

    return conn


def execute_query(query, params=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params or ())
        conn.commit()

        if query.strip().upper().startswith("INSERT"):
            return cursor.lastrowid
        return cursor.rowcount

    except sqlite3.Error as e:
        print("❌ DB ERROR")
        print("Query:", query)
        print("Params:", params)
        print("Error:", e)
        return None

    finally:
        cursor.close()
        conn.close()


def fetch_one(query, params=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params or ())
        row = cursor.fetchone()
        return dict(row) if row else None
    except sqlite3.Error as e:
        print("❌ FETCH ONE ERROR:", e)
        return None
    finally:
        cursor.close()
        conn.close()


def fetch_all(query, params=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params or ())
        rows = cursor.fetchall()
        return [dict(r) for r in rows]
    except sqlite3.Error as e:
        print("❌ FETCH ALL ERROR:", e)
        return []
    finally:
        cursor.close()
        conn.close()


# ---------------- COURSES INIT ---------------- #

def init_courses():
    courses = [
        ('Networking Essentials', 'IT Essential 360', 'Core networking concepts'),
        ('Next Generation Firewalls', 'IT Essential 360', 'Advanced firewall technologies'),
        ('Cyber Security', 'IT Essential 360', 'Security principles and practices'),
        ('Cloud Computing', 'IT Essential 360', 'Cloud infrastructure and services'),
        ('Data Essentials & Analytics', 'IT Essential 360', 'Data analysis and visualization'),
        ('Communication Training', 'IT Essential 360', 'Professional communication skills'),
        ('Soft Skill Training', 'IT Essential 360', 'Leadership and teamwork'),
        ('AI/ML', 'IT Essential 360', 'Artificial Intelligence and Machine Learning')
    ]

    for course in courses:
        execute_query(
            "INSERT OR IGNORE INTO courses (course_name, category, description) VALUES (?, ?, ?)",
            course
        )


# Backward compatibility
class DatabaseManager:
    @staticmethod
    def get_connection():
        return get_db_connection()

    @staticmethod
    def execute_query(query, params=None):
        return execute_query(query, params)

    @staticmethod
    def execute_single(query, params=None):
        return fetch_one(query, params)


db = DatabaseManager()


if not os.path.exists(DATABASE):
    print("⚠️ Database not found at:", DATABASE)
    print("👉 Run: python init_db.py")
