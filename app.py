from flask import Flask, redirect, url_for, session, render_template, request, jsonify
from config import Config
from models import db
from routes.auth import auth_bp
from routes.feedback import feedback_bp
from routes.admin import admin_bp

def create_app(config_class=Config):
    """Application factory to configure and return the Flask app."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(admin_bp)

    # Root route redirection
    @app.route('/')
    def index():
        if 'user_id' in session:
            if session.get('role') == 'admin':
                return redirect(url_for('admin.admin_view'))
            return redirect(url_for('feedback.dashboard_view'))
        return redirect(url_for('auth.login_view'))

    # Custom Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        if request.path.startswith('/api/'):
            return jsonify({'success': False, 'message': 'Resource not found.'}), 404
        return render_template('login.html', error="Page not found. Redirected here."), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        if request.path.startswith('/api/'):
            return jsonify({'success': False, 'message': 'Internal server error.'}), 500
        return "Internal Server Error", 500

    return app

if __name__ == '__main__':
    app = create_app()
    # Create tables automatically on startup for local sqlite convenience
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
