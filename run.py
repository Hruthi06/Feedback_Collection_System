from app import create_app, db

app = create_app()

if __name__ == '__main__':
    # Automatically initialize tables in database if they don't exist
    with app.app_context():
        db.create_all()
    
    print("Starting Faculty Feedback Collection System (FFCS) on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
