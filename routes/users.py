from flask import Blueprint, request, jsonify
from models import User, Appointment, db
import re

users_bp = Blueprint('users', __name__)


def validate_email(email):
    """Valida el formato del correo electrónico"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_phone(phone):
    """Valida el formato del teléfono"""
    # Accept various formats: +1234567890, 1234567890, (123) 456-7890, etc.
    pattern = r'^\+?[\d\s\-()]{8,20}$'
    return re.match(pattern, phone) is not None


@users_bp.route('/', methods=['GET'])
def get_users():
    """
    Obtiene todos los usuarios.
    
    Query params:
        - phone: Filter by phone number
        - email: Filter by email
    """
    try:
        query = User.query
        
        # Apply filters
        phone_filter = request.args.get('phone')
        if phone_filter:
            query = query.filter(User.phone.contains(phone_filter))
        
        email_filter = request.args.get('email')
        if email_filter:
            query = query.filter(User.email.contains(email_filter))
        
        users = query.order_by(User.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'count': len(users),
            'users': [user.to_dict() for user in users]
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@users_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Obtiene un usuario específico por ID"""
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        return jsonify({
            'success': True,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@users_bp.route('/', methods=['POST'])
def create_user():
    """
    Crea un nuevo usuario.
    
    Required fields:
        - phone: Número de teléfono
        - name: Nombre completo
        - email: Correo electrónico
    
    Optional fields:
        - address: Dirección
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['phone', 'name', 'email']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'success': False, 'error': f'Missing required field: {field}'}), 400
        
        # Validate email format
        if not validate_email(data['email']):
            return jsonify({'success': False, 'error': 'Invalid email format'}), 400
        
        # Validate phone format
        if not validate_phone(data['phone']):
            return jsonify({'success': False, 'error': 'Invalid phone format'}), 400
        
        # Check if phone already exists
        existing_phone = User.query.filter_by(phone=data['phone']).first()
        if existing_phone:
            return jsonify({'success': False, 'error': 'Phone number already registered'}), 409
        
        # Check if email already exists
        existing_email = User.query.filter_by(email=data['email'].lower()).first()
        if existing_email:
            return jsonify({'success': False, 'error': 'Email already registered'}), 409
        
        # Create user
        user = User(
            phone=data['phone'],
            name=data['name'],
            email=data['email'].lower(),
            address=data.get('address', '')
        )
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'User created successfully',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@users_bp.route('/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """
    Actualiza un usuario existente.
    
    Optional fields:
        - name: Nombre completo
        - phone: Número de teléfono
        - email: Correo electrónico
        - address: Dirección
    """
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # Validate and update name
        if 'name' in data:
            if len(data['name']) < 2:
                return jsonify({'success': False, 'error': 'Name must be at least 2 characters'}), 400
            user.name = data['name']
        
        # Validate and update phone
        if 'phone' in data:
            if not validate_phone(data['phone']):
                return jsonify({'success': False, 'error': 'Invalid phone format'}), 400
            
            # Check if new phone is already taken by another user
            existing_phone = User.query.filter(
                User.phone == data['phone'],
                User.id != user_id
            ).first()
            if existing_phone:
                return jsonify({'success': False, 'error': 'Phone number already registered'}), 409
            
            user.phone = data['phone']
        
        # Validate and update email
        if 'email' in data:
            if not validate_email(data['email']):
                return jsonify({'success': False, 'error': 'Invalid email format'}), 400
            
            # Check if new email is already taken by another user
            existing_email = User.query.filter(
                User.email == data['email'].lower(),
                User.id != user_id
            ).first()
            if existing_email:
                return jsonify({'success': False, 'error': 'Email already registered'}), 409
            
            user.email = data['email'].lower()
        
        # Update address
        if 'address' in data:
            user.address = data['address']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'User updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@users_bp.route('/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Elimina un usuario"""
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'User deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@users_bp.route('/search', methods=['GET'])
def search_users():
    """
    Busca usuarios por nombre, email o teléfono.
    
    Query params:
        - q: Query string (searches in name, email, phone)
    """
    try:
        query = request.args.get('q', '')
        
        if len(query) < 2:
            return jsonify({'success': False, 'error': 'Query must be at least 2 characters'}), 400
        
        users = User.query.filter(
            db.or_(
                User.name.ilike(f'%{query}%'),
                User.email.ilike(f'%{query}%'),
                User.phone.ilike(f'%{query}%')
            )
        ).order_by(User.name).limit(20).all()
        
        return jsonify({
            'success': True,
            'count': len(users),
            'users': [user.to_dict() for user in users]
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@users_bp.route('/<int:user_id>/appointments', methods=['GET'])
def get_user_appointments(user_id):
    """Obtiene las citas de un usuario específico"""
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        appointments = user.appointments.order_by(Appointment.date.desc()).all()
        
        return jsonify({
            'success': True,
            'user_id': user_id,
            'user_name': user.name,
            'count': len(appointments),
            'appointments': [apt.to_dict() for apt in appointments]
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

