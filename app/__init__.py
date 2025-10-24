from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import Config
from app.utils.filters import status_color

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize Flask extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    # Configure login
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    # Register template filters
    app.jinja_env.filters['status_color'] = status_color

    # Register blueprints
    from app.routes import main, auth, admin, parking
    # `main`, `auth`, `admin`, `parking` are Blueprint objects exported
    # from the `app.routes` package (see app/routes/__init__.py)
    app.register_blueprint(main)
    app.register_blueprint(auth)
    app.register_blueprint(admin)
    app.register_blueprint(parking)

    # Create database tables
    with app.app_context():
        db.create_all()

    # CLI commands
    @app.cli.command('create-admin')
    def create_admin():
        """Create an admin user interactively or from environment variables.

        Usage:
            flask create-admin
        Or set ADMIN_EMAIL and ADMIN_PASSWORD environment variables.
        """
        import os
        import getpass
        import click
        from app.models.user import User

        email = os.environ.get('ADMIN_EMAIL')
        password = os.environ.get('ADMIN_PASSWORD')

        if not email:
            email = click.prompt('Admin email')
        if not password:
            password = getpass.getpass('Admin password: ')

        with app.app_context():
            existing = User.query.filter_by(email=email).first()
            if existing:
                click.echo(f'Admin user with email {email} already exists')
                return

            user = User(email=email, is_admin=True)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            click.echo(f'Created admin user: {email}')

    return app 