# Routes package
from routes.whatsapp import whatsapp_bp
from routes.appointments import appointments_bp
from routes.users import users_bp

__all__ = ['whatsapp_bp', 'appointments_bp', 'users_bp']

