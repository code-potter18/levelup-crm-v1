from flask import Blueprint, request, jsonify, render_template, redirect, url_for
from flask_jwt_extended import create_access_token
from models.db_manager import fetch_one, execute_query
import hashlib

auth_bp = Blueprint('auth', __name__)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def check_password(password, hashed):
    return hash_password(password) == hashed

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        
        print(f"Login attempt: {username}, role: {role}")  # Debug
        
        # Check user credentials
        user = fetch_one("SELECT * FROM users WHERE username = ? AND role = ?", (username, role))
        
        if user and check_password(password, user['password']):
            access_token = create_access_token(identity={'username': username, 'role': role})
            print(f"Login successful: {username}")  # Debug
            # Redirect based on role
            if role == 'admin':
                return redirect('/admin/dashboard')
            else:
                return redirect('/mentor/dashboard')
        
        print("Login failed")  # Debug
        return "Invalid credentials", 401
    
    # GET request - show login page
    return render_template('login.html')

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = hash_password(request.form['password'])
        role = request.form['role']
        
        try:
            execute_query(
                "INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)",
                (username, email, password, role)
            )
            return redirect('/login')
        except:
            return "User already exists", 400
    
    return render_template('signup.html')