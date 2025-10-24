from flask import url_for
from uuid import uuid4


def login_as_admin(client, app, email='admin@example.com', password='admin123'):
    # create admin user if not exists
    with app.app_context():
        from app import db
        from app.models.user import User

        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(email=email, is_admin=True)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()

    return client.post('/login', data={'email': email, 'password': password}, follow_redirects=True)


def test_admin_dashboard_access(app, client):
    # Ensure we can log in as admin and access the dashboard
    resp = login_as_admin(client, app)
    # login should end up on index or redirect; ensure we have a 200 after follow
    assert resp.status_code == 200

    resp = client.get('/admin/')
    assert resp.status_code == 200


def test_admin_add_spot(app, client):
    # login first
    login_as_admin(client, app)

    with app.app_context():
        from app import db
        from app.models.parking import ParkingSpot

        before = ParkingSpot.query.count()

    # POST to create a new spot (use a unique spot_number to avoid collisions)
    unique_spot = f"TST{uuid4().hex[:8]}"
    resp = client.post('/admin/spots', data={
        'spot_number': unique_spot,
        'vehicle_type': 'standard',
        'status': 'available'
    }, follow_redirects=True)

    assert resp.status_code == 200

    with app.app_context():
        from app import db
        from app.models.parking import ParkingSpot

        after = ParkingSpot.query.count()
        assert after == before + 1
