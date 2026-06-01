from flask import Blueprint, request, jsonify, render_template, redirect, url_for, session, g
from models import db
from models.faculty import Faculty
from models.feedback import Feedback
from routes.auth import student_required

feedback_bp = Blueprint('feedback', __name__)

# --- VIEWS (HTML) ---

@feedback_bp.route('/dashboard', methods=['GET'])
@student_required
def dashboard_view():
    """Render Student Dashboard HTML template."""
    return render_template('dashboard.html', name=session.get('name'))

@feedback_bp.route('/feedback', methods=['GET'])
@student_required
def feedback_form_view():
    """Render Faculty Feedback Submission Form HTML template."""
    return render_template('feedback.html')

# --- API ENDPOINTS (JSON) ---

@feedback_bp.route('/api/faculty/list', methods=['GET'])
@student_required
def api_faculty_list():
    """REST API to return a list of all faculty and subjects for dropdown selection."""
    try:
        faculty_members = Faculty.query.all()
        return jsonify({
            'success': True,
            'faculty': [f.to_dict() for f in faculty_members]
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@feedback_bp.route('/api/student/stats', methods=['GET'])
@student_required
def api_student_stats():
    """REST API to return feedback submission count and details for the logged-in student."""
    student_id = session.get('user_id')
    try:
        total_submitted = Feedback.query.filter_by(student_id=student_id).count()
        # Get total available faculty members to show completed/pending ratio if appropriate
        total_faculty = Faculty.query.count()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_submitted': total_submitted,
                'total_faculty': total_faculty,
                'pending': max(0, total_faculty - total_submitted)
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@feedback_bp.route('/api/student/history', methods=['GET'])
@student_required
def api_student_history():
    """REST API to return feedback submission history for the logged-in student."""
    student_id = session.get('user_id')
    try:
        submissions = Feedback.query.filter_by(student_id=student_id).order_by(Feedback.created_at.desc()).all()
        return jsonify({
            'success': True,
            'history': [sub.to_dict() for sub in submissions]
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@feedback_bp.route('/api/feedback/submit', methods=['POST'])
@student_required
def api_feedback_submit():
    """REST API endpoint to submit new feedback."""
    student_id = session.get('user_id')
    data = request.get_json() or {}
    
    faculty_id = data.get('faculty_id')
    rating_teaching = data.get('rating_teaching')
    rating_knowledge = data.get('rating_knowledge')
    rating_communication = data.get('rating_communication')
    rating_punctuality = data.get('rating_punctuality')
    rating_interaction = data.get('rating_interaction')
    comment = data.get('comment', '').strip()

    # Validations
    if not faculty_id:
        return jsonify({'success': False, 'message': 'Faculty selection is required.'}), 400

    ratings = [rating_teaching, rating_knowledge, rating_communication, rating_punctuality, rating_interaction]
    if any(r is None or not (1 <= int(r) <= 5) for r in ratings):
        return jsonify({'success': False, 'message': 'All 5 ratings are required and must be between 1 and 5.'}), 400

    # Check if student already gave feedback for this specific faculty member to prevent duplicates
    duplicate = Feedback.query.filter_by(student_id=student_id, faculty_id=faculty_id).first()
    if duplicate:
        return jsonify({'success': False, 'message': 'You have already submitted feedback for this faculty member.'}), 400

    try:
        new_feedback = Feedback(
            student_id=student_id,
            faculty_id=faculty_id,
            rating_teaching=int(rating_teaching),
            rating_knowledge=int(rating_knowledge),
            rating_communication=int(rating_communication),
            rating_punctuality=int(rating_punctuality),
            rating_interaction=int(rating_interaction),
            comment=comment
        )
        db.session.add(new_feedback)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Feedback submitted successfully!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500
