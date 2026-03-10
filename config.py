import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuración global de la aplicación"""
    
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///chatbox.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # WhatsApp Web Configuration
    WHATSAPP_HEADLESS = os.environ.get('WHATSAPP_HEADLESS', 'False').lower() == 'true'
    WHATSAPP_SESSION_PATH = os.environ.get('WHATSAPP_SESSION_PATH', 'whatsapp_session')
    WHATSAPP_TIMEOUT = int(os.environ.get('WHATSAPP_TIMEOUT', '30'))
    
    # Email Configuration
    SMTP_HOST = os.environ.get('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
    SMTP_USER = os.environ.get('SMTP_USER', '')
    SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')
    EMAIL_FROM = os.environ.get('EMAIL_FROM', '')
    
    # Business Hours (24-hour format)
    BUSINESS_START_HOUR = 9
    BUSINESS_END_HOUR = 18
    APPOINTMENT_DURATION_MINUTES = 60
    
    # Appointment time slots
    TIME_SLOTS = [
        '09:00', '10:00', '11:00', '12:00', 
        '13:00', '14:00', '15:00', '16:00', '17:00'
    ]

