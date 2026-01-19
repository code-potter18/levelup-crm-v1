from flask import Flask, render_template, request, jsonify, send_from_directory, session, redirect
from flask_cors import CORS
import os
from models.db_manager import execute_query, fetch_one, fetch_all

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)
app.secret_key = 'supersecretkey'

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------- LOGIN / LOGOUT ---------------- #

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = fetch_one(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password)
        )

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']

            if user['role'] == 'admin':
                return redirect('/admin/dashboard')
            else:
                return redirect('/mentor/dashboard')

        return render_template('login.html', error="Invalid username or password")

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# ---------------- BASIC ROUTES ---------------- #

@app.route('/')
def index():
    return redirect('/login')


@app.route('/admin/dashboard')
def admin_dashboard():
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/login')
    return render_template('admin_dashboard.html')


@app.route('/mentor/dashboard')
def mentor_dashboard():
    if 'role' not in session or session['role'] != 'mentor':
        return redirect('/login')

    students = fetch_all("""
        SELECT 
            s.student_id,
            s.full_name,
            s.mobile_number,
            s.batch_number,
            p.payment_status
        FROM students s
        LEFT JOIN payments p ON s.student_id = p.student_id
        ORDER BY s.student_id DESC
    """)
    return render_template('mentor_dashboard.html', students=students)


# ---------------- ADMIN APIs ---------------- #

@app.route('/api/admin/students', methods=['POST'])
def enroll_student():
    if 'role' not in session or session['role'] != 'admin':
        return jsonify({"error": "Unauthorized"}), 401

    data = request.form.to_dict()

    student_id = execute_query("""
        INSERT INTO students 
        (full_name, mobile_number, college_name, batch_number, status)
        VALUES (?, ?, ?, ?, ?)
    """, (
        data['full_name'],
        data['mobile_number'],
        data['college_name'],
        data['batch_number'],
        'Active'
    ))

    total_fee = float(data.get('total_fee', 0))
    amount_paid = float(data.get('amount_paid', 0))
    payment_status = 'Paid' if amount_paid >= total_fee else 'Due'

    execute_query("""
        INSERT INTO payments 
        (student_id, total_fee, amount_paid, payment_mode, payment_status)
        VALUES (?, ?, ?, ?, ?)
    """, (
        student_id,
        total_fee,
        amount_paid,
        data.get('payment_mode', 'Cash'),
        payment_status
    ))

    return jsonify({"success": True, "student_id": student_id})


@app.route('/api/admin/students', methods=['GET'])
def get_students():
    if 'role' not in session or session['role'] != 'admin':
        return jsonify({"error": "Unauthorized"}), 401

    students = fetch_all("""
        SELECT 
            s.student_id,
            s.full_name,
            s.mobile_number,
            s.college_name,
            s.batch_number,
            IFNULL(p.total_fee,0) total_fee,
            IFNULL(p.amount_paid,0) amount_paid,
            IFNULL(p.payment_status,'Pending') payment_status
        FROM students s
        LEFT JOIN payments p ON s.student_id = p.student_id
        ORDER BY s.student_id DESC
    """)
    return jsonify(students)


@app.route('/api/admin/stats')
def admin_stats():
    if 'role' not in session or session['role'] != 'admin':
        return jsonify({"error": "Unauthorized"}), 401

    return jsonify({
        "total_students": fetch_one("SELECT COUNT(*) c FROM students")['c'],
        "pending_payments": fetch_one("SELECT COUNT(*) c FROM payments WHERE payment_status='Due'")['c'],
        "total_revenue": fetch_one("SELECT IFNULL(SUM(amount_paid),0) s FROM payments")['s']
    })


# ---------------- MENTOR ROUTES ---------------- #

@app.route('/mentor/students')
def mentor_students_page():
    if 'role' not in session or session['role'] != 'mentor':
        return redirect('/login')

    students = fetch_all("""
        SELECT 
            s.student_id,
            s.full_name,
            s.mobile_number,
            s.batch_number,
            p.payment_status
        FROM students s
        LEFT JOIN payments p ON s.student_id = p.student_id
        ORDER BY s.student_id DESC
    """)
    return render_template('mentor_students.html', students=students)


@app.route('/mentor/student/<int:student_id>')
def mentor_student_detail(student_id):
    if 'role' not in session or session['role'] != 'mentor':
        return redirect('/login')

    student = fetch_one("""
        SELECT 
            s.student_id,
            s.full_name,
            s.mobile_number,
            s.college_name,
            s.batch_number,
            p.total_fee,
            p.amount_paid,
            p.payment_status
        FROM students s
        LEFT JOIN payments p ON s.student_id = p.student_id
        WHERE s.student_id = ?
    """, (student_id,))

    if not student:
        return "Student not found", 404

    return render_template('mentor_student_detail.html', student=student)


# ---------------- AI CHATBOT ---------------- #

@app.route('/ai-chatbot')
def ai_chatbot():
    if 'role' not in session:
        return redirect('/login')
    return render_template('chatbot.html')


@app.route('/chatbot', methods=['POST'])
def chatbot():
    if 'role' not in session:
        return jsonify({"reply": "Unauthorized"}), 401

    role = session['role']
    msg = request.json.get('message', '').lower()

    # COMMON
    if "hi" in msg or "hello" in msg:
        return jsonify({"reply": f"Hello 👋 I am LevelUp AI Assistant ({role.capitalize()})"})

    # ---------------- ADMIN ---------------- #
    if role == 'admin':

        if "total students" in msg:
            c = fetch_one("SELECT COUNT(*) c FROM students")['c']
            return jsonify({"reply": f"Total students enrolled: {c}"})

        if "revenue" in msg:
            r = fetch_one("SELECT IFNULL(SUM(amount_paid),0) s FROM payments")['s']
            return jsonify({"reply": f"Total revenue collected: ₹{r}"})

        if "pending" in msg:
            c = fetch_one("SELECT COUNT(*) c FROM payments WHERE payment_status='Due'")['c']
            return jsonify({"reply": f"Students with pending payments: {c}"})

        if "list students" in msg or "all students" in msg:
            rows = fetch_all("SELECT full_name FROM students ORDER BY student_id DESC LIMIT 5")
            names = ", ".join([r['full_name'] for r in rows])
            return jsonify({"reply": f"Recent students: {names}"})

    # ---------------- MENTOR ---------------- #
    if role == 'mentor':

        if "student" in msg or "fee" in msg or "payment" in msg:
            words = msg.split()
            name = None

            for w in words:
                res = fetch_one(
                    "SELECT full_name FROM students WHERE LOWER(full_name) LIKE ?",
                    (f"%{w}%",)
                )
                if res:
                    name = res['full_name']
                    break

            if not name:
                return jsonify({"reply": "Please mention the student name clearly."})

            student = fetch_one("""
                SELECT 
                    s.full_name,
                    s.batch_number,
                    p.total_fee,
                    p.amount_paid,
                    p.payment_status
                FROM students s
                LEFT JOIN payments p ON s.student_id = p.student_id
                WHERE s.full_name = ?
            """, (name,))

            if not student:
                return jsonify({"reply": "Student not found."})

            reply = (
                f"📘 Student: {student['full_name']}<br>"
                f"📚 Batch: {student['batch_number']}<br>"
                f"💰 Total Fee: ₹{student['total_fee']}<br>"
                f"✅ Paid: ₹{student['amount_paid']}<br>"
                f"⚠️ Status: {student['payment_status']}"
            )
            return jsonify({"reply": reply})

        if "batch" in msg:
            batch = ''.join(filter(str.isdigit, msg))
            rows = fetch_all(
                "SELECT full_name FROM students WHERE batch_number = ?",
                (batch,)
            )
            if not rows:
                return jsonify({"reply": "No students found in this batch."})

            names = ", ".join([r['full_name'] for r in rows])
            return jsonify({"reply": f"Students in batch {batch}: {names}"})

    return jsonify({
        "reply": "I can help with students, fees, batches, and payments. Please ask clearly."
    })


# ---------------- FILE UPLOAD ---------------- #

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


# ---------------- RUN ---------------- #

if __name__ == '__main__':
    print("🚀 LevelUp CRM RUNNING")
    app.run(debug=True)
