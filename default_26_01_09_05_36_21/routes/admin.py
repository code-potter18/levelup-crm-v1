from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.db_manager import execute_query, fetch_one, fetch_all
from werkzeug.utils import secure_filename
from config import Config
import os

admin_bp = Blueprint('admin', __name__)

# ================= ADMIN REQUIRED DECORATOR =================
def admin_required(fn):
    @jwt_required()
    def wrapper(*args, **kwargs):
        identity = get_jwt_identity()
        if identity.get('role') != 'admin':
            return jsonify({"msg": "Admin access required"}), 403
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper


# ================= ENROLL STUDENT =================
@admin_bp.route('/students', methods=['POST'])
@admin_required
def enroll_student():
    try:
        data = request.form
        files = request.files

        # ---------- INSERT STUDENT (AUTO student_id) ----------
        student_id = execute_query("""
            INSERT INTO students (
                full_name, mobile_number, parent_name, parent_mobile,
                email, date_of_birth, gender, address,
                education_details, college_name, batch_number,
                aadhaar_path, photo_path, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('full_name', ''),
            data.get('mobile_number', ''),
            data.get('parent_name', ''),
            data.get('parent_mobile', ''),
            data.get('email', ''),
            data.get('date_of_birth', ''),
            data.get('gender', ''),
            data.get('address', ''),
            data.get('education_details', ''),
            data.get('college_name', ''),
            data.get('batch_number', ''),
            None,
            None,
            'Active'
        ))

        if not student_id:
            return jsonify({"msg": "Student insert failed"}), 500

        # ---------- FILE UPLOAD ----------
        photo_path = None
        aadhaar_path = None

        if 'photo' in files and files['photo'].filename:
            photo = files['photo']
            photo_name = secure_filename(f"student_{student_id}_photo_{photo.filename}")
            photo.save(os.path.join(Config.UPLOAD_FOLDER, photo_name))
            photo_path = photo_name

        if 'aadhaar' in files and files['aadhaar'].filename:
            aadhaar = files['aadhaar']
            aadhaar_name = secure_filename(f"student_{student_id}_aadhaar_{aadhaar.filename}")
            aadhaar.save(os.path.join(Config.UPLOAD_FOLDER, aadhaar_name))
            aadhaar_path = aadhaar_name

        execute_query(
            "UPDATE students SET photo_path=?, aadhaar_path=? WHERE student_id=?",
            (photo_path, aadhaar_path, student_id)
        )

        # ---------- COURSES ----------
        course_ids = data.get('course_ids', '').split(',')
        for cid in course_ids:
            if cid.strip():
                execute_query(
                    "INSERT INTO student_courses (student_id, course_id) VALUES (?, ?)",
                    (student_id, int(cid.strip()))
                )

        # ---------- PAYMENT ----------
        total_fee = float(data.get('total_fee', 0))
        amount_paid = float(data.get('amount_paid', 0))
        pay_status = 'Paid' if amount_paid >= total_fee else ('Partial' if amount_paid > 0 else 'Due')

        execute_query("""
            INSERT INTO payments (
                student_id, total_fee, amount_paid,
                payment_mode, payment_method, payment_status
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            student_id,
            total_fee,
            amount_paid,
            data.get('payment_mode', 'Cash'),
            data.get('payment_method', ''),
            pay_status
        ))

        return jsonify({
            "msg": "Student enrolled successfully",
            "student_id": student_id
        }), 201

    except Exception as e:
        print("Enroll Error:", e)
        return jsonify({"msg": str(e)}), 500


# ================= GET ALL STUDENTS =================
@admin_bp.route('/students', methods=['GET'])
@jwt_required()
def get_all_students():
    students = fetch_all(
        "SELECT * FROM students ORDER BY enrollment_date DESC"
    )
    return jsonify(students), 200


# ================= GET SINGLE STUDENT =================
@admin_bp.route('/students/<int:student_id>', methods=['GET'])
@jwt_required()
def get_student(student_id):
    student = fetch_one(
        "SELECT * FROM students WHERE student_id=?",
        (student_id,)
    )
    if not student:
        return jsonify({"msg": "Student not found"}), 404

    courses = fetch_all("""
        SELECT c.* FROM courses c
        JOIN student_courses sc ON c.course_id = sc.course_id
        WHERE sc.student_id=?
    """, (student_id,))

    payment = fetch_one(
        "SELECT * FROM payments WHERE student_id=?",
        (student_id,)
    )

    return jsonify({
        "student": student,
        "courses": courses,
        "payment": payment
    }), 200


# ================= SEARCH STUDENTS =================
@admin_bp.route('/students/search', methods=['GET'])
@jwt_required()
def search_students():
    q = request.args.get('q', '')
    students = fetch_all("""
        SELECT * FROM students
        WHERE CAST(student_id AS TEXT) LIKE ?
           OR full_name LIKE ?
           OR mobile_number LIKE ?
        ORDER BY enrollment_date DESC
    """, (f"%{q}%", f"%{q}%", f"%{q}%"))
    return jsonify(students), 200


# ================= COURSES =================
@admin_bp.route('/courses', methods=['GET'])
@jwt_required()
def get_courses():
    return jsonify(fetch_all("SELECT * FROM courses ORDER BY course_name")), 200


# ================= DASHBOARD STATS =================
@admin_bp.route('/dashboard-stats', methods=['GET'])
@admin_required
def dashboard_stats():
    total_students = fetch_one(
        "SELECT COUNT(*) AS c FROM students"
    )['c']

    pending_payments = fetch_one(
        "SELECT COUNT(*) AS c FROM payments WHERE payment_status!='Paid'"
    )['c']

    revenue = fetch_one(
        "SELECT SUM(amount_paid) AS t FROM payments"
    )['t'] or 0

    return jsonify({
        "total_students": total_students,
        "pending_payments": pending_payments,
        "total_revenue": float(revenue)
    }), 200


# ================= UPDATE PAYMENT =================
@admin_bp.route('/payments/<int:student_id>', methods=['PUT'])
@admin_required
def update_payment(student_id):
    data = request.json
    amount_paid = float(data['amount_paid'])
    total_fee = float(data['total_fee'])
    status = 'Paid' if amount_paid >= total_fee else ('Partial' if amount_paid > 0 else 'Due')

    execute_query("""
        UPDATE payments
        SET total_fee=?, amount_paid=?, payment_mode=?, payment_status=?
        WHERE student_id=?
    """, (
        total_fee,
        amount_paid,
        data.get('payment_mode', 'Cash'),
        status,
        student_id
    ))

    return jsonify({"msg": "Payment updated"}), 200


# ================= UPDATE STUDENT =================
@admin_bp.route('/students/<int:student_id>', methods=['PUT'])
@admin_required
def update_student(student_id):
    data = request.json
    execute_query("""
        UPDATE students
        SET full_name=?, mobile_number=?, email=?, address=?, status=?
        WHERE student_id=?
    """, (
        data.get('full_name'),
        data.get('mobile_number'),
        data.get('email'),
        data.get('address'),
        data.get('status', 'Active'),
        student_id
    ))
    return jsonify({"msg": "Student updated"}), 200


# ================= DELETE STUDENT =================
@admin_bp.route('/students/<int:student_id>', methods=['DELETE'])
@admin_required
def delete_student(student_id):
    execute_query("DELETE FROM student_courses WHERE student_id=?", (student_id,))
    execute_query("DELETE FROM payments WHERE student_id=?", (student_id,))
    execute_query("DELETE FROM attendance WHERE student_id=?", (student_id,))
    execute_query("DELETE FROM assignments WHERE student_id=?", (student_id,))
    execute_query("DELETE FROM feedback WHERE student_id=?", (student_id,))
    execute_query("DELETE FROM students WHERE student_id=?", (student_id,))
    return jsonify({"msg": "Student deleted"}), 200
