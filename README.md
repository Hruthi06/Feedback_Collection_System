# Faculty Feedback Collection System (FFCS)

A web-based platform built to collect, analyze, and manage student feedback on faculty performance. This system provides a premium glassmorphic user experience, secure authentication mechanisms, interactive evaluation star widgets, and a comprehensive administrator dashboard containing statistical analysis graphs and review moderation controls.

---

## 🌟 Features

### 🎓 Student Features
- **Secure Registration & Login**: Account creation with bcrypt-hashed password protection.
- **Student Dashboard**: Welcome statistics, completion progress metrics, and a dynamic historical submission log.
- **Evaluation Form**: Dropdown selectors for active faculty. Evaluates faculty members across **5 key performance metrics** using interactive glowing star widgets:
  1. *Teaching Quality*
  2. *Subject Knowledge*
  3. *Communication Skills*
  4. *Punctuality & Time Management*
  5. *Student Interaction & Support*
- **Comments Section**: Allows students to leave detailed constructive reviews.

### 🛡️ Administrator Features
- **Overview Stat Cards**: Dynamic counters for *Total Students*, *Total Feedback Submissions*, *Total Faculty*, and *Overall System Average Rating*.
- **Chart.js Analytics Panels**: Three real-time data charts:
  - *Faculty Performance Comparison* (Vertical bar charts showing faculty overall averages)
  - *Subject-wise Ratings* (Polar area comparison charts representing courses)
  - *Monthly Submission Trends* (Area line chart representing feedback volume over time)
- **Interactive Audit Log Table**: Real-time searching, filter queries by Faculty selection, Course title text, or minimum star ratings.
- **Moderation Actions**: Instant removal of inappropriate feedback entries with safe warning confirmations.
- **CSV Data Export**: One-click download containing complete feedback data rows.

---

## 🛠️ Technology Stack
- **Frontend**: HTML5, CSS3 (Custom Glassmorphic Styling), JavaScript (ES6 AJAX), Bootstrap 5, FontAwesome, Chart.js
- **Backend**: Python 3, Flask Web Framework (REST APIs, Blueprints, Session context)
- **Database**: PostgreSQL (via Supabase / Flask-SQLAlchemy) with local SQLite fallback database configuration.
- **Authentication**: Bcrypt password hashing.

---

## 📁 Folder Structure

```text
Feedback_Collection_System/
│
├── app.py                  # Application factory bootstrapper
├── config.py               # Settings (PostgreSQL/SQLite database config)
├── run.py                  # Development server execution script
├── seed.py                 # DB initializer & initial faculty database loader
├── requirements.txt        # Python library dependencies
│
├── database/
│   └── schema.sql          # Raw PostgreSQL database schema definitions
│
├── models/                 # SQLAlchemy Model Declarations
│   ├── __init__.py         
│   ├── student.py          
│   ├── faculty.py          
│   ├── feedback.py         
│   └── admin.py            
│
├── routes/                 # Blueprint Route Controllers
│   ├── auth.py             # Login, Registration, Logout APIs
│   ├── feedback.py         # Student dashboard and submission API
│   └── admin.py            # Analytics API, search/filter table, delete actions
│
└── static/                 # Static Assets
    ├── css/
    │   └── style.css       # Custom Glassmorphic CSS style definition
    └── js/
        └── main.js         # Fetch handlers and toast notification alerts
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+ installed on your system.

### Installation & Launch

1. **Activate Virtual Environment & Install Dependencies**:
   Open a terminal in the project directory and run:
   ```powershell
   # Create a virtual environment (if not already done)
   python -m venv venv
   
   # Activate the environment
   .\venv\Scripts\activate
   
   # Install required libraries
   pip install -r requirements.txt
   ```

2. **Seed Default Data & Run Server**:
   ```powershell
   # Create schema and seed mock data
   python seed.py
   
   # Run the local Flask server
   python run.py
   ```

3. **Access the Web App**:
   Open your browser and navigate to **[http://127.0.0.1:5000](http://127.0.0.1:5000)**.

---

## 🔑 Login Credentials

### Student Profile
- Register your student account directly on the sign-up page in the application.

### Administrator Profile
- **Username**: `admin`
- **Password**: `admin123`