from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app.models.parking import ParkingSpot, Vehicle, ParkingSession
from app import db
from datetime import datetime, timezone
from config import Config
import json

bp = Blueprint('parking', __name__, url_prefix='/parking')

@bp.route('/scan', methods=['POST'])
def scan_qr():
    qr_data = request.json.get('qr_data')
    if not qr_data:
        return jsonify({'error': 'No QR data provided'}), 400
    
    try:
        # Parse QR data
        vehicle_data = json.loads(qr_data)
        license_plate = vehicle_data.get('license_plate')
        
        # Find vehicle by license plate
        vehicle = Vehicle.query.filter_by(license_plate=license_plate).first()
        if not vehicle:
            return jsonify({'error': 'Vehicle not found'}), 404
        
        # Check for active session
        active_session = ParkingSession.query.filter_by(
            vehicle_id=vehicle.id,
            status='active'
        ).first()
        
        if active_session:
            # Vehicle is exiting
            active_session.exit_time = datetime.now(timezone.utc)
            active_session.status = 'completed'
            
            # Calculate fee
            hours = (active_session.exit_time - active_session.entry_time).total_seconds() / 3600
            active_session.fee = round(hours * Config.BASE_HOURLY_RATE, 2)
            
            # Free up the spot
            spot = ParkingSpot.query.get(active_session.spot_id)
            spot.status = 'available'
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Exit recorded successfully',
                'details': {
                    'license_plate': vehicle.license_plate,
                    'owner_name': vehicle.owner_name,
                    'spot_number': spot.spot_number,
                    'duration': str(active_session.exit_time - active_session.entry_time),
                    'fee': active_session.fee
                }
            })
        else:
            # Vehicle is entering
            # Find available spot matching vehicle type
            available_spot = ParkingSpot.query.filter_by(
                status='available',
                vehicle_type=vehicle.vehicle_type
            ).first()
            
            if not available_spot:
                return jsonify({'error': 'No available spots for this vehicle type'}), 404
            
            # Create new session
            session = ParkingSession(
                vehicle_id=vehicle.id,
                spot_id=available_spot.id,
                entry_time=datetime.now(timezone.utc),
                status='active'
            )
            
            # Update spot status
            available_spot.status = 'occupied'
            
            db.session.add(session)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Entry recorded successfully',
                'details': {
                    'license_plate': vehicle.license_plate,
                    'owner_name': vehicle.owner_name,
                    'spot_number': available_spot.spot_number,
                    'entry_time': session.entry_time.strftime('%Y-%m-%d %H:%M:%S')
                }
            })
    except json.JSONDecodeError:
        return jsonify({'error': 'Invalid QR code data'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/spots/<int:spot_id>/update', methods=['POST'])
@login_required
def update_spot_status(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)
    data = request.get_json()
    new_status = data.get('status')
    
    if new_status not in ['available', 'reserved', 'maintenance']:
        return jsonify({'success': False, 'message': 'Invalid status'}), 400
    
    spot.status = new_status
    db.session.commit()
    return jsonify({'success': True})

@bp.route('/sessions/<int:session_id>/end', methods=['POST'])
@login_required
def end_parking_session(session_id):
    session = ParkingSession.query.get_or_404(session_id)
    
    if session.status != 'active':
        return jsonify({'success': False, 'message': 'Session already ended'}), 400
    
    # Update session
    session.exit_time = datetime.now(timezone.utc)
    session.status = 'completed'
    
    # Update spot status
    session.spot.status = 'available'
    
    # Calculate fee (simple hourly rate for now)
    hours = (session.exit_time - session.entry_time).total_seconds() / 3600
    session.fee = round(hours * 5.0, 2)  # $5 per hour
    
    db.session.commit()
    return jsonify({'success': True})

@bp.route('/spots/status')
def get_spots_status():
    spots = ParkingSpot.query.all()
    return jsonify({
        'spots': [{
            'id': spot.id,
            'number': spot.spot_number,
            'status': spot.status,
            'vehicle_type': spot.vehicle_type
        } for spot in spots]
    }) 