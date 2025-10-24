from app import db
from datetime import datetime, timezone
import uuid

class ParkingSpot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    spot_number = db.Column(db.String(10), unique=True, nullable=False)
    vehicle_type = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='available')  # available, occupied, reserved, maintenance
    current_session = db.relationship('ParkingSession', backref='spot', uselist=False)
    
    def __repr__(self):
        return f'<ParkingSpot {self.spot_number}>'

class Vehicle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    license_plate = db.Column(db.String(20), unique=True, nullable=False)
    vehicle_type = db.Column(db.String(20), nullable=False)
    owner_name = db.Column(db.String(100))
    owner_contact = db.Column(db.String(20))
    current_session = db.relationship('ParkingSession', backref='vehicle', uselist=False)
    
    def __repr__(self):
        return f'<Vehicle {self.license_plate}>'

class ParkingSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    qr_code = db.Column(db.String(36), unique=True, default=lambda: str(uuid.uuid4()))
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.id'), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False)
    entry_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    exit_time = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='active')  # active, completed, expired
    fee = db.Column(db.Float, default=0.0)
    
    def calculate_cost(self, base_rate):
        if not self.exit_time:
            return None
        duration = self.exit_time - self.entry_time
        hours = duration.total_seconds() / 3600
        return round(hours * base_rate, 2)
    
    def __repr__(self):
        return f'<ParkingSession {self.id}>' 