# Smart Parking System

A full-stack web application for managing parking spots using QR codes and real-time monitoring.

## Features

- Real-time parking spot availability display
- QR code-based entry/exit system
- Admin dashboard with analytics
- Dynamic pricing support
- Mobile responsive design

## Tech Stack

- Backend: Python (Flask)
- Frontend: HTML, CSS (Bootstrap), JavaScript
- Database: SQLite with SQLAlchemy ORM
- QR Code Generation: qrcode library
- Charts: Chart.js

## Project Structure

```
smart_parking/
├── app/
│   ├── __init__.py
│   ├── models/
│   ├── routes/
│   ├── static/
│   ├── templates/
│   └── utils/
├── config.py
├── requirements.txt
└── run.py
```

## Setup Instructions

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Initialize the database:
   ```bash
   flask db init
   flask db migrate
   flask db upgrade
   ```

4. Run the application:
   ```bash
   python run.py
   ```

5. Access the application at `http://localhost:5000`

## Running the app (Windows)

Activate the project's virtual environment and run the app:

```
E:\\smart_parking\\venv\\Scripts\\activate
E:\\smart_parking\\venv\\Scripts\\python.exe e:\\smart_parking\\run.py
```

## Running the smoke tests (pytest)

Install test deps (already in `requirements.txt`) and run pytest:

```
E:\\smart_parking\\venv\\Scripts\\python.exe -m pip install -r e:\\smart_parking\\requirements.txt
E:\\smart_parking\\venv\\Scripts\\python.exe -m pytest -q
```

There is a small smoke test at `tests/test_smoke.py` which verifies key routes return successful responses.

## Environment Variables

Create a `.env` file in the root directory with the following variables:
```
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your-secret-key
```

## Admin Access

Default admin credentials:
- Username: admin@example.com
- Password: admin123

(Change these credentials in production!) 