from flask import Blueprint, render_template, jsonify
from app.models.parking import ParkingSpot
from app import db

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/parking-status')
def parking_status():
    spots = ParkingSpot.query.all()
    status = {
        'total': len(spots),
        'available': sum(1 for spot in spots if spot.status == 'available'),
        'occupied': sum(1 for spot in spots if spot.status == 'occupied'),
        'reserved': sum(1 for spot in spots if spot.status == 'reserved'),
        'maintenance': sum(1 for spot in spots if spot.status == 'maintenance'),
        'spots': [{
            'id': spot.id,
            'number': spot.spot_number,
            'type': spot.vehicle_type,
            'status': spot.status
        } for spot in spots]
    }
    return jsonify(status)

@bp.route('/parking-map')
def parking_map():
    spots = ParkingSpot.query.all()
    return render_template('parking_map.html', spots=spots) 