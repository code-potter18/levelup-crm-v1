import sqlite3

conn = sqlite3.connect('levelup_crm.db')
cursor = conn.cursor()

print("Creating tables...")

cursor.execute('''CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    role TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS students (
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
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS courses (
    course_id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_name TEXT NOT NULL,
    category TEXT,
    description TEXT
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS student_courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    course_id INTEGER,
    enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    total_fee REAL,
    amount_paid REAL,
    payment_mode TEXT,
    payment_method TEXT,
    payment_status TEXT,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    mentor_id INTEGER,
    date DATE,
    status TEXT,
    remarks TEXT
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS assignments (
    assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    mentor_id INTEGER,
    title TEXT,
    description TEXT,
    assigned_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    due_date DATE,
    status TEXT DEFAULT 'Pending'
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS feedback (
    feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    mentor_id INTEGER,
    technical_performance INTEGER,
    practical_performance INTEGER,
    communication_skills INTEGER,
    overall_remarks TEXT,
    feedback_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)''')

print("Tables created")

courses = [
    ('Networking Essentials', 'IT Essential 360', 'Networking'),
    ('Next Generation Firewalls', 'IT Essential 360', 'Firewalls'),
    ('Cyber Security', 'IT Essential 360', 'Security'),
    ('Cloud Computing', 'IT Essential 360', 'Cloud'),
    ('Data Essentials & Analytics', 'IT Essential 360', 'Data'),
    ('Communication Training', 'IT Essential 360', 'Communication'),
    ('Soft Skill Training', 'IT Essential 360', 'Soft Skills'),
    ('AI/ML', 'IT Essential 360', 'AI ML')
]

for course in courses:
    cursor.execute('INSERT OR IGNORE INTO courses (course_name, category, description) VALUES (?, ?, ?)', course)

print("Courses added")

conn.commit()
conn.close()

print("Database ready!")
print("Run: python app.py")