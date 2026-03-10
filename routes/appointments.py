from flask import Blueprint, request, jsonify
from models import Appointment, User, db
from services.validation_service import validation_service
from services.email_service import email_service
from datetime import datetime

appointments_bp = Blueprint('appointments', __name__)


@appointments_bp.route('/', methods=['GET'])
def get_appointments():
    """
    Obtiene todas las citas.
    
    Query params:
        - date: Filter by date (YYYY-MM-DD)
        - status: Filter by status (pending, confirmed, cancelled)
    """
    try:
        query = Appointment.query
        
        # Apply filters
        date_filter = request.args.get('date')
        if date_filter:
            query = query.filter(Appointment.date == datetime.strptime(date_filter, '%Y-%m-%d').date())
        
        status_filter = request.args.get('status')
        if status_filter:
            query = query.filter(Appointment.status == status_filter)
        
        appointments = query.order_by(Appointment.date, Appointment.time).all()
        
        return jsonify({
            'success': True,
            'count': len(appointments),
            'appointments': [apt.to_dict() for apt in appointments]
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@appointments_bp.route('/<int:appointment_id>', methods=['GET'])
def get_appointment(appointment_id):
    """Obtiene una cita específica por ID"""
    try:
        appointment = Appointment.query.get(appointment_id)
        
        if not appointment:
            return jsonify({'success': False, 'error': 'Appointment not found'}), 404
        
        return jsonify({
            'success': True,
            'appointment': appointment.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@appointments_bp.route('/', methods=['POST'])
def create_appointment():
    """
    Crea una nueva cita.
    
    Required fields:
        - user_id: ID del usuario
        - date: Fecha (YYYY-MM-DD)
        - time: Hora (HH:MM)
    Optional:
        - description: Descripción de la cita
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['user_id', 'date', 'time']
        for field in required_fields:
            if field not in data:
                return jsonify({'success': False, 'error': f'Missing required field: {field}'}), 400
        
        # Validate user exists
        user = User.query.get(data['user_id'])
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        # Validate appointment
        is_valid, message = validation_service.validate_appointment(
            data['date'], 
            data['time']
        )
        
        if not is_valid:
            return jsonify({'success': False, 'error': message}), 400
        
        # Create appointment
        appointment = Appointment(
            user_id=data['user_id'],
            date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
            time=data['time'],
            status='confirmed',
            description=data.get('description', '')
        )
        
        db.session.add(appointment)
        db.session.commit()
        
        # Send confirmation email
        email_service.send_appointment_confirmation(
            user_email=user.email,
            user_name=user.name,
            appointment_date=data['date'],
            appointment_time=data['time']
        )
        
        return jsonify({
            'success': True,
            'message': 'Appointment created successfully',
            'appointment': appointment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@appointments_bp.route('/<int:appointment_id>', methods=['PUT'])
def update_appointment(appointment_id):
    """
    Actualiza una cita existente.
    
    Optional fields:
        - date: Nueva fecha (YYYY-MM-DD)
        - time: Nueva hora (HH:MM)
        - status: Nuevo estado
        - description: Nueva descripción
    """
    try:
        appointment = Appointment.query.get(appointment_id)
        
        if not appointment:
            return jsonify({'success': False, 'error': 'Appointment not found'}), 404
        
        data = request.get_json()
        
        # Validate and update date if provided
        if 'date' in data:
            is_valid, message = validation_service.is_valid_date(data['date'])
            if not is_valid:
                return jsonify({'success': False, 'error': message}), 400
            appointment.date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        
        # Validate and update time if provided
        if 'time' in data:
            # Check availability excluding current appointment
            date_str = data.get('date', appointment.date.strftime('%Y-%m-%d'))
            is_valid, message = validation_service.is_slot_available(
                date_str, 
                data['time'],
                exclude_appointment_id=appointment_id
            )
            if not is_valid:
                return jsonify({'success': False, 'error': message}), 400
            appointment.time = data['time']
        
        # Update other fields
        if 'status' in data:
            appointment.status = data['status']
        
        if 'description' in data:
            appointment.description = data['description']
        
        db.session.commit()
        
        # Send email notification if status changed to confirmed
        if data.get('status') == 'confirmed':
            user = appointment.user
            email_service.send_appointment_confirmation(
                user_email=user.email,
                user_name=user.name,
                appointment_date=appointment.date.strftime('%Y-%m-%d'),
                appointment_time=appointment.time
            )
        
        return jsonify({
            'success': True,
            'message': 'Appointment updated successfully',
            'appointment': appointment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@appointments_bp.route('/<int:appointment_id>', methods=['DELETE'])
def delete_appointment(appointment_id):
    """Cancela una cita (soft delete)"""
    try:
        appointment = Appointment.query.get(appointment_id)
        
        if not appointment:
            return jsonify({'success': False, 'error': 'Appointment not found'}), 404
        
        # Soft delete - just change status
        appointment.status = 'cancelled'
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Appointment cancelled successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@appointments_bp.route('/available-slots', methods=['GET'])
def get_available_slots():
    """
    Obtiene los horarios disponibles para una fecha específica.
    
    Query params:
        - date: Fecha (YYYY-MM-DD)
    """
    try:
        date_str = request.args.get('date')
        
        if not date_str:
            return jsonify({'success': False, 'error': 'Date parameter required'}), 400
        
        # Validate date
        is_valid, message = validation_service.is_valid_date(date_str)
        if not is_valid:
            return jsonify({'success': False, 'error': message}), 400
        
        # Get available slots
        slots = validation_service.get_available_slots(date_str)
        
        return jsonify({
            'success': True,
            'date': date_str,
            'available_slots': slots
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@appointments_bp.route('/validate', methods=['POST'])
def validate_appointment():
    """
    Valida una cita sin crearla.
    
    Required fields:
        - date: Fecha (YYYY-MM-DD)
        - time: Hora (HH:MM)
    """
    try:
        data = request.get_json()
        
        if not data or 'date' not in data or 'time' not in data:
            return jsonify({'success': False, 'error': 'Date and time required'}), 400
        
        is_valid, message = validation_service.validate_appointment(
            data['date'],
            data['time']
        )
        
        return jsonify({
            'success': is_valid,
            'valid': is_valid,
            'message': message
        }), 200 if is_valid else 400
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

