from flask import Flask, redirect, url_for
from flask_login import LoginManager
from models.models import db, User
from config import config
import os

def create_app(config_name='development'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    
    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Register blueprints
    from routes.auth_routes import auth_bp
    from routes.transaction_routes import transaction_bp
    from routes.budget_routes import budget_bp
    from routes.report_routes import report_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(transaction_bp, url_prefix='/')
    app.register_blueprint(budget_bp, url_prefix='/')
    app.register_blueprint(report_bp, url_prefix='/')
    
    # Root redirect
    @app.route('/')
    def index():
        return redirect(url_for('transaction.dashboard'))
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app

if __name__ == '__main__':
    app = create_app(os.environ.get('FLASK_ENV', 'development'))
    app.run(host='0.0.0.0', port=5000, debug=True)