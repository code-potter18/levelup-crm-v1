from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.db_manager import execute_query, fetch_all

mentor_bp = Blueprint('mentor', __name__)

# ================= ATTENDANCE =================
@mentor_bp.route('/attendance', methods=['POST'])
@jwt_required()
def mark_attendance():
    identity = get_jwt_identity()
    data = request.json  # list of records

    for record in data:
        # Check if already exists
        existing = fetch_all(
            "SELECT attendance_id FROM attendance WHERE student_id=? AND mentor_id=? AND date=?",
            (record['student_id'], identity['id'], record['date'])
        )

        if existing:
            execute_query(
                "UPDATE attendance SET status=?, remarks=? WHERE attendance_id=?",
                (record['status'], record.get('remarks', ''), existing[0]['attendance_id'])
            )
        else:
            execute_query(
                "INSERT INTO attendance (student_id, mentor_id, date, status, remarks) VALUES (?, ?, ?, ?, ?)",
                (record['student_id'], identity['id'], record['date'], record['status'], record.get('remarks', ''))
            )

    return jsonify({"msg": "Attendance updated"}), 200


# ================= FEEDBACK =================
@mentor_bp.route('/feedback', methods=['POST'])
@jwt_required()
def add_feedback():
    identity = get_jwt_identity()
    data = request.json

    execute_query("""
        INSERT INTO feedback (
            student_id, mentor_id, technical_performance,
            practical_performance, communication_skills, overall_remarks
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, (
        data['student_id'],
        identity['id'],
        data['technical'],
        data['practical'],
        data['communication'],
        data['remarks']
    ))

    return jsonify({"msg": "Feedback submitted"}), 201


# ================= ASSIGNMENTS =================
@mentor_bp.route('/assignments', methods=['POST'])
@jwt_required()
def create_assignment():
    identity = get_jwt_identity()
    data = request.json

    execute_query("""
        INSERT INTO assignments (student_id, mentor_id, title, description, due_date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        data['student_id'],
        identity['id'],
        data['title'],
        data['description'],
        data['due_date']
    ))

    return jsonify({"msg": "Assignment created"}), 201


# ================= STUDENTS =================
@mentor_bp.route('/students', methods=['GET'])
@jwt_required()
def get_mentor_students():
    students = fetch_all("""
        SELECT student_id, full_name, mobile_number, email, batch_number
        FROM students
        ORDER BY enrollment_date DESC
    """)
    return jsonify(students), 200
