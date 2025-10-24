from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.models.parking import ParkingSpot, Vehicle, ParkingSession
from app.models.user import User
from app import db
from datetime import datetime
import qrcode
from io import BytesIO
import base64
import json

bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@bp.route('/')
@login_required
@admin_required
def dashboard():
    spots = ParkingSpot.query.all()
    active_sessions = ParkingSession.query.filter_by(status='active').all()
    return render_template('admin/dashboard.html', spots=spots, active_sessions=active_sessions)

@bp.route('/vehicles', methods=['GET', 'POST'])
@login_required
@admin_required
def vehicles():
    if request.method == 'POST':
        license_plate = request.form.get('license_plate')
        vehicle_type = request.form.get('vehicle_type')
        owner_name = request.form.get('owner_name')
        owner_contact = request.form.get('owner_contact')
        
        if not license_plate:
            flash('License plate is required', 'danger')
            return redirect(url_for('admin.vehicles'))
        
        # Check if vehicle already exists
        existing_vehicle = Vehicle.query.filter_by(license_plate=license_plate).first()
        if existing_vehicle:
            flash('Vehicle with this license plate already exists', 'danger')
            return redirect(url_for('admin.vehicles'))
        
        try:
            vehicle = Vehicle(
                license_plate=license_plate,
                vehicle_type=vehicle_type,
                owner_name=owner_name,
                owner_contact=owner_contact
            )
            db.session.add(vehicle)
            db.session.commit()
            
            # Generate QR code with vehicle details
            qr_data = {
                'license_plate': vehicle.license_plate,
                'vehicle_type': vehicle.vehicle_type,
                'owner_name': vehicle.owner_name
            }
            
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(json.dumps(qr_data))
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Convert to base64 for display
            buffered = BytesIO()
            img.save(buffered, format="PNG")
            qr_code = base64.b64encode(buffered.getvalue()).decode()
            
            flash('Vehicle registered successfully', 'success')
            return render_template('admin/vehicles.html', 
                                vehicles=Vehicle.query.all(),
                                qr_code=qr_code,
                                new_vehicle=vehicle)
        except Exception as e:
            db.session.rollback()
            flash('Error registering vehicle', 'danger')
            return redirect(url_for('admin.vehicles'))
    
    vehicles = Vehicle.query.all()
    return render_template('admin/vehicles.html', vehicles=vehicles)

@bp.route('/spots', methods=['GET', 'POST'])
@login_required
@admin_required
def spots():
    if request.method == 'POST':
        spot_number = request.form.get('spot_number')
        vehicle_type = request.form.get('vehicle_type')
        status = request.form.get('status')
        
        if not spot_number:
            flash('Spot number is required', 'danger')
            return redirect(url_for('admin.spots'))
        
        # Check if spot number already exists
        existing_spot = ParkingSpot.query.filter_by(spot_number=spot_number).first()
        if existing_spot:
            flash('Spot number already exists', 'danger')
            return redirect(url_for('admin.spots'))
        
        try:
            spot = ParkingSpot(
                spot_number=spot_number,
                vehicle_type=vehicle_type,
                status=status
            )
            db.session.add(spot)
            db.session.commit()
            flash('Parking spot added successfully', 'success')
        except Exception as e:
            db.session.rollback()
            flash('Error adding parking spot', 'danger')
        return redirect(url_for('admin.spots'))
    
    spots = ParkingSpot.query.all()
    return render_template('admin/spots.html', spots=spots)

@bp.route('/analytics')
@login_required
@admin_required
def analytics():
    # Get parking statistics
    total_spots = ParkingSpot.query.count()
    occupied_spots = ParkingSpot.query.filter_by(status='occupied').count()
    active_sessions = ParkingSession.query.filter_by(status='active').count()
    
    # Get recent sessions for chart
    recent_sessions = ParkingSession.query.order_by(ParkingSession.entry_time.desc()).limit(10).all()
    
    return render_template('admin/analytics.html',
                         total_spots=total_spots,
                         occupied_spots=occupied_spots,
                         active_sessions=active_sessions,
                         recent_sessions=recent_sessions) 