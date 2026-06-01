import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

class Config:
    # Flask application secret key for sessions
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-this-in-production')
    
    # Database URI configuration
    # If DATABASE_URL is provided (e.g. from Supabase), use it. Otherwise, fall back to a local SQLite database.
    database_url = os.environ.get('DATABASE_URL')
    
    if database_url:
        # SQLAlchemy 1.4+ requires 'postgresql://' instead of legacy 'postgres://' URLs
        if database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
        SQLALCHEMY_DATABASE_URI = database_url
    else:
        # Safe SQLite fallback in the root of the project
        SQLALCHEMY_DATABASE_URI = 'sqlite:///feedback.db'
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session options
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
