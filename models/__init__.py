from flask_sqlalchemy import SQLAlchemy

# Instantiate the SQLAlchemy database object
db = SQLAlchemy()

# Import models here to register them with the metadata
from models.student import Student
from models.faculty import Faculty
from models.feedback import Feedback
from models.admin import Admin
