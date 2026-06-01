from models import db

class Faculty(db.Model):
    __tablename__ = 'faculty'

    id = db.Column(db.Integer, primary_key=True)
    faculty_name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    subject = db.Column(db.String(100), nullable=False)

    # Relationship to feedback submissions
    feedbacks = db.relationship('Feedback', backref='faculty', lazy=True, cascade="all, delete-orphan")

    def __init__(self, faculty_name, department, subject):
        self.faculty_name = faculty_name
        self.department = department
        self.subject = subject

    def to_dict(self):
        return {
            'id': self.id,
            'faculty_name': self.faculty_name,
            'department': self.department,
            'subject': self.subject
        }
