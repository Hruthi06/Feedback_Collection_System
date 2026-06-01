from flask import Blueprint, request, jsonify, render_template, session, make_response
from models import db
from models.student import Student
from models.faculty import Faculty
from models.feedback import Feedback
from routes.auth import admin_required
from collections import defaultdict
import csv
from io import StringIO

admin_bp = Blueprint('admin', __name__)

# --- VIEWS (HTML) ---

@admin_bp.route('/admin', methods=['GET'])
@admin_required
def admin_view():
    """Render Admin Dashboard HTML template."""
    return render_template('admin.html', name=session.get('name'))

# --- API ENDPOINTS (JSON) ---

@admin_bp.route('/api/admin/stats', methods=['GET'])
@admin_required
def api_admin_stats():
    """REST API to return total metrics count for overview cards."""
    try:
        total_students = Student.query.count()
        total_feedback = Feedback.query.count()
        total_faculty = Faculty.query.count()
        
        # Calculate overall average rating
        feedbacks = Feedback.query.all()
        overall_avg = 0
        if feedbacks:
            overall_avg = sum(f.average_rating for f in feedbacks) / len(feedbacks)
            
        return jsonify({
            'success': True,
            'stats': {
                'total_students': total_students,
                'total_feedback': total_feedback,
                'total_faculty': total_faculty,
                'overall_average': round(overall_avg, 2)
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@admin_bp.route('/api/admin/feedback', methods=['GET'])
@admin_required
def api_admin_feedback_list():
    """REST API to query, search, and filter feedback submissions."""
    search_query = request.args.get('search', '').strip()
    faculty_id = request.args.get('faculty_id')
    subject = request.args.get('subject', '').strip()
    rating_min = request.args.get('rating_min')

    try:
        query = Feedback.query.join(Student).join(Faculty)
        
        # Filter by faculty
        if faculty_id:
            query = query.filter(Feedback.faculty_id == int(faculty_id))
            
        # Filter by subject
        if subject:
            query = query.filter(Faculty.subject.ilike(f"%{subject}%"))
            
        # Filter by search string (across student name, faculty name, subject, or comments)
        if search_query:
            pattern = f"%{search_query}%"
            query = query.filter(
                db.or_(
                    Student.name.ilike(pattern),
                    Faculty.faculty_name.ilike(pattern),
                    Faculty.subject.ilike(pattern),
                    Feedback.comment.ilike(pattern)
                )
            )

        feedbacks = query.order_by(Feedback.created_at.desc()).all()
        
        # Post-filter by average rating in python to keep it database-agnostic
        results = []
        for f in feedbacks:
            f_dict = f.to_dict()
            if rating_min:
                if f_dict['average_rating'] < float(rating_min):
                    continue
            results.append(f_dict)
            
        return jsonify({
            'success': True,
            'feedback': results
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@admin_bp.route('/api/admin/feedback/delete/<int:feedback_id>', methods=['DELETE'])
@admin_required
def api_delete_feedback(feedback_id):
    """REST API to delete an inappropriate feedback record."""
    try:
        feedback_item = Feedback.query.get(feedback_id)
        if not feedback_item:
            return jsonify({'success': False, 'message': 'Feedback not found.'}), 404
            
        db.session.delete(feedback_item)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Feedback deleted successfully.'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@admin_bp.route('/api/admin/analytics', methods=['GET'])
@admin_required
def api_admin_analytics():
    """REST API to generate grouped data for Chart.js dashboard charts."""
    try:
        feedbacks = Feedback.query.all()
        
        # 1. Faculty Performance Averages
        faculty_ratings = defaultdict(list)
        for fb in feedbacks:
            faculty_ratings[fb.faculty.faculty_name].append(fb.average_rating)
            
        faculty_analytics = []
        for name, ratings in faculty_ratings.items():
            faculty_analytics.append({
                'name': name,
                'average': round(sum(ratings) / len(ratings), 2),
                'count': len(ratings)
            })
            
        # 2. Subject-wise Ratings Averages
        subject_ratings = defaultdict(list)
        for fb in feedbacks:
            subject_ratings[fb.faculty.subject].append(fb.average_rating)
            
        subject_analytics = []
        for subject, ratings in subject_ratings.items():
            subject_analytics.append({
                'subject': subject,
                'average': round(sum(ratings) / len(ratings), 2)
            })

        # 3. Monthly Trends (Database-agnostic date formatting)
        monthly_trends = defaultdict(int)
        for fb in feedbacks:
            # Format: 'Jan 2026'
            month_str = fb.created_at.strftime('%b %Y')
            monthly_trends[month_str] += 1
            
        # Chronological sort order helper
        sorted_months = sorted(monthly_trends.keys(), key=lambda x: db.func.strptime(x, '%b %Y') if hasattr(db.func, 'strptime') else x)
        trend_analytics = [{'month': m, 'count': monthly_trends[m]} for m in sorted_months]
        
        return jsonify({
            'success': True,
            'faculty_performance': faculty_analytics,
            'subject_ratings': subject_analytics,
            'monthly_trends': trend_analytics
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@admin_bp.route('/api/admin/export', methods=['GET'])
@admin_required
def api_export_csv():
    """REST API to export all feedback as a downloadable CSV file."""
    try:
        feedbacks = Feedback.query.all()
        
        # Prepare CSV writing in memory
        si = StringIO()
        cw = csv.writer(si)
        
        # Header Row
        cw.writerow([
            'Feedback ID', 'Student Name', 'Student Email', 'Faculty Name', 'Department', 'Subject',
            'Teaching Quality', 'Subject Knowledge', 'Communication Skills', 'Punctuality', 'Student Interaction',
            'Overall Average', 'Comment', 'Submitted At'
        ])
        
        for fb in feedbacks:
            cw.writerow([
                fb.id,
                fb.student.name if fb.student else 'N/A',
                fb.student.email if fb.student else 'N/A',
                fb.faculty.faculty_name if fb.faculty else 'N/A',
                fb.faculty.department if fb.faculty else 'N/A',
                fb.faculty.subject if fb.faculty else 'N/A',
                fb.rating_teaching,
                fb.rating_knowledge,
                fb.rating_communication,
                fb.rating_punctuality,
                fb.rating_interaction,
                round(fb.average_rating, 2),
                fb.comment or '',
                fb.created_at.strftime('%Y-%m-%d %H:%M:%S')
            ])
            
        output = make_response(si.getvalue())
        output.headers["Content-Disposition"] = "attachment; filename=faculty_feedback_report.csv"
        output.headers["Content-type"] = "text/csv"
        return output
    except Exception as e:
        return make_response(jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500)
