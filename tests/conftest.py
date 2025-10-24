import pytest
from app import create_app


@pytest.fixture(scope='session')
def app():
    app = create_app()
    app.config['TESTING'] = True
    # Use an in-memory sqlite for tests to avoid touching disk DB
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.app_context():
        # create tables
        from app import db
        db.create_all()
    return app


@pytest.fixture(scope='function')
def client(app):
    return app.test_client()
