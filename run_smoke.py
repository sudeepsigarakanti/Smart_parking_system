"""Quick smoke test for the smart_parking Flask app.

This script imports create_app, uses the Flask test client to
request a few public endpoints, and prints the HTTP status and a
short preview of the response. Run with the project's venv Python.

Usage (Windows cmd):
E:\smart_parking\venv\Scripts\python.exe e:\smart_parking\run_smoke.py
"""
import json
from app import create_app


def pretty_print(resp):
    ct = resp.headers.get('Content-Type', '')
    body = resp.get_data(as_text=True) or ''
    preview = body[:300].replace('\n', ' ') if body else ''
    print(f"  status={resp.status_code} content-type={ct} preview={preview!r}")


def main():
    app = create_app()
    app.testing = True

    client = app.test_client()

    routes = [
        ('GET', '/'),
        ('GET', '/parking-status'),
        ('GET', '/parking-map'),
        ('GET', '/parking/spots/status'),
    ]

    print('App config:')
    print('  SQLALCHEMY_DATABASE_URI =', app.config.get('SQLALCHEMY_DATABASE_URI'))

    with app.app_context():
        for method, path in routes:
            print(f'Requesting {method} {path}')
            if method == 'GET':
                resp = client.get(path)
            else:
                resp = client.post(path)
            pretty_print(resp)

        # Try a POST to /parking/scan with invalid payload to ensure route handles errors
        print('Requesting POST /parking/scan (invalid payload)')
        resp = client.post('/parking/scan', json={'bad': 'data'})
        pretty_print(resp)


if __name__ == '__main__':
    main()
