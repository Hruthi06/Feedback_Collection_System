from flask import Blueprint, request, jsonify, render_template, redirect, url_for, session, g
from functools import wraps
from models import db
from models.student import Student
from models.admin import Admin

auth_bp = Blueprint('auth', __name__)

def student_required(f):
    """Decorator to restrict access to logged-in students."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'student':
            if request.is_json or request.path.startswith('/api/'):
                return jsonify({'success': False, 'message': 'Authentication required (Student).'}), 401
            return redirect(url_for('auth.login_view'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to restrict access to logged-in admins."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            if request.is_json or request.path.startswith('/api/'):
                return jsonify({'success': False, 'message': 'Authentication required (Admin).'}), 401
            return redirect(url_for('auth.login_view'))
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.before_app_request
def load_logged_in_user():
    """Load logged-in user context before every request."""
    user_id = session.get('user_id')
    role = session.get('role')
    
    g.user = None
    if user_id is not None:
        if role == 'student':
            g.user = Student.query.get(user_id)
        elif role == 'admin':
            g.user = Admin.query.get(user_id)

# --- VIEWS (HTML) ---

@auth_bp.route('/login', methods=['GET'])
def login_view():
    """Render the Login template."""
    if 'user_id' in session:
        return redirect(url_for('admin.admin_view') if session.get('role') == 'admin' else url_for('feedback.dashboard_view'))
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET'])
def register_view():
    """Render the Register template."""
    if 'user_id' in session:
        return redirect(url_for('admin.admin_view') if session.get('role') == 'admin' else url_for('feedback.dashboard_view'))
    return render_template('register.html')

# --- API ENDPOINTS (JSON) ---

@auth_bp.route('/api/register', methods=['POST'])
def api_register():
    """REST API endpoint for student registration."""
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    confirm_password = data.get('confirm_password', '')

    if not name or not email or not password:
        return jsonify({'success': False, 'message': 'All fields are required.'}), 400

    if password != confirm_password:
        return jsonify({'success': False, 'message': 'Passwords do not match.'}), 400

    # Check if student already exists
    existing_student = Student.query.filter_by(email=email).first()
    if existing_student:
        return jsonify({'success': False, 'message': 'A student with this email already exists.'}), 400

    try:
        new_student = Student(name=name, email=email, password=password)
        db.session.add(new_student)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Registration successful! You can now log in.'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@auth_bp.route('/api/login', methods=['POST'])
def api_login():
    """REST API endpoint for authentication (Student and Admin)."""
    data = request.get_json() or {}
    email_or_username = data.get('email', '').strip()
    password = data.get('password', '')
    role = data.get('role', 'student').strip() # 'student' or 'admin'

    if not email_or_username or not password:
        return jsonify({'success': False, 'message': 'Email/Username and password are required.'}), 400

    if role == 'admin':
        # Admin login: search by username
        user = Admin.query.filter_by(username=email_or_username).first()
        if user and user.check_password(password):
            # Establish session
            session.clear()
            session['user_id'] = user.id
            session['role'] = 'admin'
            session['name'] = user.username
            return jsonify({
                'success': True, 
                'message': 'Admin login successful.', 
                'redirect': url_for('admin.admin_view')
            })
    else:
        # Student login: search by email
        user = Student.query.filter_by(email=email_or_username.lower()).first()
        if user and user.check_password(password):
            # Establish session
            session.clear()
            session['user_id'] = user.id
            session['role'] = 'student'
            session['name'] = user.name
            return jsonify({
                'success': True, 
                'message': 'Student login successful.', 
                'redirect': url_for('feedback.dashboard_view')
            })

    return jsonify({'success': False, 'message': 'Invalid credentials. Please check and try again.'}), 401

@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():
    """Logs out the user by clearing the session."""
    session.clear()
    if request.is_json or request.path.startswith('/api/'):
        return jsonify({'success': True, 'message': 'Logged out successfully.'})
    return redirect(url_for('auth.login_view'))
