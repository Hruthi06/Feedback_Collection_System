import os
from flask import Flask
from config import Config
from models import db
from models.student import Student
from models.faculty import Faculty
from models.feedback import Feedback
from models.admin import Admin

def seed_database():
    print("Initializing Flask app for seeding...")
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)

    with app.app_context():
        print("Re-creating database tables...")
        # Create all tables (Flask-SQLAlchemy maps models to tables)
        db.create_all()

        print("Checking if admin account exists...")
        # Check if default admin exists, if not, create it
        default_admin = Admin.query.filter_by(username='admin').first()
        if not default_admin:
            print("Creating default admin account ('admin' / 'admin123')...")
            admin_user = Admin(username='admin', password='admin123', role='admin')
            db.session.add(admin_user)
        else:
            print("Admin account already exists.")

        print("Checking if faculty members exist...")
        if Faculty.query.count() == 0:
            print("Seeding initial faculty and subject list...")
            faculties = [
                Faculty(faculty_name="Dr. Emily Carter", department="Computer Science", subject="Machine Learning"),
                Faculty(faculty_name="Prof. Alan Turing", department="Computer Science", subject="Theory of Computation"),
                Faculty(faculty_name="Dr. Grace Hopper", department="Computer Science", subject="Compiler Design"),
                Faculty(faculty_name="Prof. Richard Feynman", department="Physics", subject="Quantum Mechanics"),
                Faculty(faculty_name="Dr. Ada Lovelace", department="Mathematics", subject="Discrete Mathematics"),
                Faculty(faculty_name="Dr. Marie Curie", department="Chemistry", subject="Physical Chemistry")
            ]
            db.session.bulk_save_objects(faculties)
            print(f"Successfully seeded {len(faculties)} faculty members.")
        else:
            print("Faculty data already exists, skipping seeding.")

        db.session.commit()
        print("Database seeding completed successfully!")

if __name__ == '__main__':
    seed_database()
