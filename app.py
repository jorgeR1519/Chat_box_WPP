from flask import Flask, jsonify, request
from flask_cors import CORS
from config import Config
from models import db
from routes import whatsapp_bp, appointments_bp, users_bp
import os


def create_app(config_class=Config):
    """Factory function to create the Flask application"""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Enable CORS
    CORS(app)
    
    # Initialize database
    db.init_app(app)
    
    # Register blueprints
    app.register_blueprint(whatsapp_bp, url_prefix='/api/whatsapp')
    app.register_blueprint(appointments_bp, url_prefix='/api/appointments')
    app.register_blueprint(users_bp, url_prefix='/api/users')
    
    # Root endpoint
    @app.route('/')
    def index():
        return jsonify({
            'name': 'ChatBox WhatsApp API',
            'version': '1.0.0',
            'description': 'API para agendamiento de citas por WhatsApp',
            'endpoints': {
                'whatsapp': '/api/whatsapp/webhook',
                'appointments': '/api/appointments',
                'users': '/api/users'
            }
        })
    
    # Health check endpoint
    @app.route('/health')
    def health():
        return jsonify({
            'status': 'healthy',
            'database': 'connected' if db.engine else 'disconnected'
        })
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'success': False,
            'error': 'Endpoint not found'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500
    
    return app


# Create the application
app = create_app()


def init_db():
    """Initialize the database tables"""
    with app.app_context():
        db.create_all()
        print("✅ Database tables created successfully!")


if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Run the application
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    print(f"""
🚀 Starting ChatBox WhatsApp API
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 Server running at: http://localhost:{port}
📱 WhatsApp webhook: http://localhost:{port}/api/whatsapp/webhook
📅 Appointments API: http://localhost:{port}/api/appointments
👥 Users API: http://localhost:{port}/api/users
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 Para desarrollo local con ngrok:
   ngrok http {port}
   
   Luego configura el webhook de Twilio con:
   https://your-ngrok-url.ngrok-free.app/api/whatsapp/webhook
""")
    
    app.run(host='0.0.0.0', port=port, debug=debug)

