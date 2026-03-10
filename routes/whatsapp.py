from flask import Blueprint, request, jsonify
from services.whatsapp_service import whatsapp_service
import os

whatsapp_bp = Blueprint('whatsapp', __name__)


@whatsapp_bp.route('/start', methods=['POST'])
def start_whatsapp():
    """
    Inicia WhatsApp Web con Selenium.
    
    Body (JSON):
        - headless: boolean (opcional) - Ejecutar sin interfaz gráfica
    """
    try:
        data = request.get_json() or {}
        headless = data.get('headless', False)
        
        success = whatsapp_service.start_whatsapp(headless=headless)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'WhatsApp Web iniciado correctamente. Por favor escanea el código QR.'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Error al iniciar WhatsApp Web'
            }), 500
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@whatsapp_bp.route('/stop', methods=['POST'])
def stop_whatsapp():
    """Detiene WhatsApp Web"""
    try:
        whatsapp_service.stop_whatsapp()
        
        return jsonify({
            'success': True,
            'message': 'WhatsApp Web detenido'
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@whatsapp_bp.route('/send', methods=['POST'])
def send_message():
    """
    Envía un mensaje de WhatsApp.
    
    Body (JSON):
        - to: Número de teléfono (formato: +1234567890)
        - message: Mensaje a enviar
    """
    try:
        data = request.get_json()
        
        if not data or 'to' not in data or 'message' not in data:
            return jsonify({'success': False, 'error': 'Missing to or message'}), 400
        
        to = data['to'].replace('whatsapp:', '').replace('+', '')
        message = data['message']
        
        success = whatsapp_service.send_message(to, message)
        
        if success:
            return jsonify({'success': True, 'message': 'Message sent'}), 200
        else:
            return jsonify({'success': False, 'error': 'Failed to send message'}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@whatsapp_bp.route('/test/message', methods=['POST'])
def test_message():
    """
    Endpoint de prueba para simular un mensaje entrante.
    
    Body (JSON):
        - from: Número de teléfono
        - message: Mensaje recibido
    """
    try:
        data = request.get_json()
        
        if not data or 'from' not in data or 'message' not in data:
            return jsonify({'success': False, 'error': 'Missing from or message'}), 400
        
        from_phone = data['from']
        message = data['message']
        
        # Process message through WhatsApp service
        response = whatsapp_service.handle_incoming_message(from_phone, message)
        
        return jsonify({
            'success': True,
            'from': from_phone,
            'message_received': message,
            'response': response
        }), 200
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@whatsapp_bp.route('/status', methods=['GET'])
def get_status():
    """Obtiene el estado de WhatsApp Web"""
    return jsonify({
        'running': whatsapp_service.whatsapp.is_running
    }), 200


@whatsapp_bp.route('/health', methods=['GET'])
def health_check():
    """Endpoint para verificar que el servidor está funcionando"""
    return jsonify({
        'status': 'ok',
        'service': 'WhatsApp Service',
        'whatsapp_running': whatsapp_service.whatsapp.is_running
    }), 200

