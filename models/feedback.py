from datetime import datetime
from models import db

class Feedback(db.Model):
    __tablename__ = 'feedback'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    faculty_id = db.Column(db.Integer, db.ForeignKey('faculty.id', ondelete='CASCADE'), nullable=False)
    
    # Rating fields (1-5 range check in database)
    rating_teaching = db.Column(db.Integer, nullable=False)
    rating_knowledge = db.Column(db.Integer, nullable=False)
    rating_communication = db.Column(db.Integer, nullable=False)
    rating_punctuality = db.Column(db.Integer, nullable=False)
    rating_interaction = db.Column(db.Integer, nullable=False)
    
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __init__(self, student_id, faculty_id, rating_teaching, rating_knowledge, 
                 rating_communication, rating_punctuality, rating_interaction, comment=None):
        self.student_id = student_id
        self.faculty_id = faculty_id
        self.rating_teaching = int(rating_teaching)
        self.rating_knowledge = int(rating_knowledge)
        self.rating_communication = int(rating_communication)
        self.rating_punctuality = int(rating_punctuality)
        self.rating_interaction = int(rating_interaction)
        self.comment = comment

    @property
    def average_rating(self):
        """Calculate the average rating across all five metrics for this submission."""
        ratings = [
            self.rating_teaching,
            self.rating_knowledge,
            self.rating_communication,
            self.rating_punctuality,
            self.rating_interaction
        ]
        return sum(ratings) / len(ratings)

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'student_name': self.student.name if self.student else None,
            'faculty_id': self.faculty_id,
            'faculty_name': self.faculty.faculty_name if self.faculty else None,
            'subject': self.faculty.subject if self.faculty else None,
            'rating_teaching': self.rating_teaching,
            'rating_knowledge': self.rating_knowledge,
            'rating_communication': self.rating_communication,
            'rating_punctuality': self.rating_punctuality,
            'rating_interaction': self.rating_interaction,
            'average_rating': round(self.average_rating, 2),
            'comment': self.comment,
            'created_at': self.created_at.isoformat()
        }
