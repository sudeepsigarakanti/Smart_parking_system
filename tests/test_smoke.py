import pytest


def test_core_routes(client):
    # client fixture is provided in conftest (below) via app.test_client()
    resp = client.get('/')
    assert resp.status_code == 200

    resp = client.get('/parking-status')
    assert resp.status_code == 200
    assert resp.is_json
    data = resp.get_json()
    assert 'spots' in data or 'available' in data

    resp = client.get('/parking-map')
    assert resp.status_code == 200

    resp = client.get('/parking/spots/status')
    assert resp.status_code == 200
    assert resp.is_json

