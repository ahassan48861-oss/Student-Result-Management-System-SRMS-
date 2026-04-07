from flask import Flask, redirect, url_for
from flask_login import LoginManager
from werkzeug.security import generate_password_hash

from models import db, Admin
from routes.auth      import auth_bp
from routes.dashboard import dashboard_bp
from routes.students  import students_bp
from routes.subjects  import subjects_bp
from routes.marks     import marks_bp
from routes.results   import results_bp
from routes.public    import public_bp

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY']         = 'srms-fyp-hub-secret-key-2026'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    login_manager = LoginManager(app)
    login_manager.login_view    = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return Admin.query.get(int(user_id))

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(subjects_bp)
    app.register_blueprint(marks_bp)
    app.register_blueprint(results_bp)
    app.register_blueprint(public_bp)

    with app.app_context():
        db.create_all()
        # Create default admin if not exists
        if not Admin.query.filter_by(username='admin').first():
            admin = Admin(
                username      = 'admin',
                password_hash = generate_password_hash('admin123')
            )
            db.session.add(admin)
            db.session.commit()
            print("Default admin created  →  username: admin  |  password: admin123")

    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
