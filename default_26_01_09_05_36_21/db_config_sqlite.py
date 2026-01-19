import sqlite3
import os

# SQLite database file
DATABASE = 'levelup_crm.db'

def get_db_connection():
    """Create and return a database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn

def init_db():
    """Initialize database with tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # ---------------- USERS TABLE ---------------- #
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            role TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert default admin and mentor accounts
    cursor.execute('''
        INSERT OR IGNORE INTO users (username, password, email, role)
        VALUES 
        ('admin1', 'admin123', 'admin@example.com', 'admin'),
        ('mentor1', 'mentor123', 'mentor@example.com', 'mentor')
    ''')

    # ---------------- STUDENTS TABLE ---------------- #
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            mobile_number TEXT,
            parent_name TEXT,
            parent_mobile TEXT,
            email TEXT,
            date_of_birth DATE,
            gender TEXT,
            address TEXT,
            education_details TEXT,
            college_name TEXT,
            batch_number TEXT,
            aadhaar_path TEXT,
            photo_path TEXT,
            enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'Active'
        )
    ''')
    
    # ---------------- COURSES TABLE ---------------- #
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            course_id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL,
            category TEXT,
            description TEXT
        )
    ''')
    
    # Insert default courses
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
        cursor.execute('INSERT OR IGNORE INTO courses (course_name, category, description) VALUES (?, ?, ?)', course)
    
    # ---------------- STUDENT_COURSES TABLE ---------------- #
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS student_courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            course_id INTEGER,
            enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (course_id) REFERENCES courses(course_id)
        )
    ''')
    
    # ---------------- PAYMENTS TABLE ---------------- #
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            total_fee REAL,
            amount_paid REAL,
            payment_mode TEXT,
            payment_method TEXT,
            payment_status TEXT,
            payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id)
        )
    ''')
    
    # ---------------- ATTENDANCE TABLE ---------------- #
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            mentor_id INTEGER,
            date DATE,
            status TEXT,
            remarks TEXT,
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (mentor_id) REFERENCES users(id)
        )
    ''')
    
    # ---------------- ASSIGNMENTS TABLE ---------------- #
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS assignments (
            assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            mentor_id INTEGER,
            title TEXT,
            description TEXT,
            assigned_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            due_date DATE,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (mentor_id) REFERENCES users(id)
        )
    ''')
    
    # ---------------- FEEDBACK TABLE ---------------- #
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            mentor_id INTEGER,
            technical_performance INTEGER,
            practical_performance INTEGER,
            communication_skills INTEGER,
            overall_remarks TEXT,
            feedback_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (mentor_id) REFERENCES users(id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")
    print("✅ Default users: admin1/admin123 (admin) and mentor1/mentor123 (mentor)")

# ---------------- RUN INIT ---------------- #
if __name__ == '__main__':
    init_db()
