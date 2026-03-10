import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from config import Config


class EmailService:
    """Servicio para enviar correos electrónicos"""
    
    def __init__(self):
        self.smtp_host = Config.SMTP_HOST
        self.smtp_port = Config.SMTP_PORT
        self.smtp_user = Config.SMTP_USER
        self.smtp_password = Config.SMTP_PASSWORD
        self.email_from = Config.EMAIL_FROM
    
    def send_appointment_confirmation(self, user_email, user_name, appointment_date, appointment_time):
        """
        Envía un correo de confirmación de cita al usuario.
        
        Args:
            user_email: Correo electrónico del usuario
            user_name: Nombre del usuario
            appointment_date: Fecha de la cita (string YYYY-MM-DD)
            appointment_time: Hora de la cita (string HH:MM)
            
        Returns:
            bool: True si el correo fue enviado exitosamente
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = '📅 Confirmación de tu cita'
            msg['From'] = self.email_from
            msg['To'] = user_email
            
            # Format date for display
            try:
                date_obj = datetime.strptime(appointment_date, '%Y-%m-%d')
                formatted_date = date_obj.strftime('%d de %B de %Y')
            except:
                formatted_date = appointment_date
            
            # Plain text version
            text_content = f"""
Hola {user_name},

Tu cita ha sido confirmada exitosamente.

Detalles de tu cita:
- Fecha: {formatted_date}
- Hora: {appointment_time}

Por favor, arrives 10 minutos antes de tu cita.

Si necesitas reprogramar o cancelar, por favor contáctanos con anticipación.

Saludos,
Equipo de Citas
"""
            
            # HTML version
            html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; }}
        .content {{ padding: 20px; background-color: #f9f9f9; }}
        .details {{ background-color: white; padding: 15px; border-radius: 5px; margin: 15px 0; }}
        .details strong {{ color: #4CAF50; }}
        .footer {{ text-align: center; padding: 20px; color: #666; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>✅ Cita Confirmada</h1>
        </div>
        <div class="content">
            <p>Hola <strong>{user_name}</strong>,</p>
            <p>Tu cita ha sido confirmada exitosamente. ¡Gracias por confiar en nosotros!</p>
            
            <div class="details">
                <p><strong>📅 Fecha:</strong> {formatted_date}</p>
                <p><strong>🕐 Hora:</strong> {appointment_time}</p>
            </div>
            
            <p><strong>📍 Nota:</strong> Por favor, arrives 10 minutos antes de tu cita.</p>
            
            <p>Si necesitas reprogramar o cancelar, por favor contáctanos con anticipación.</p>
        </div>
        <div class="footer">
            <p>Este es un correo automático. Por favor no responder a este mensaje.</p>
        </div>
    </div>
</body>
</html>
"""
            
            # Attach both versions
            msg.attach(MIMEText(text_content, 'plain'))
            msg.attach(MIMEText(html_content, 'html'))
            
            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            print(f"✅ Email de confirmación enviado a {user_email}")
            return True
            
        except Exception as e:
            print(f"❌ Error al enviar email: {str(e)}")
            return False
    
    def send_appointment_reminder(self, user_email, user_name, appointment_date, appointment_time):
        """
        Envía un recordatorio de cita al usuario (para uso futuro).
        """
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = '⏰ Recordatorio de tu cita mañana'
            msg['From'] = self.email_from
            msg['To'] = user_email
            
            text_content = f"""
Hola {user_name},

Este es un recordatorio de tu cita programada para mañana:
- Fecha: {appointment_date}
- Hora: {appointment_time}

Por favor, no olvides asistir.

Saludos,
Equipo de Citas
"""
            
            html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background-color: #FF9800; color: white; padding: 20px; text-align: center; }}
        .content {{ padding: 20px; background-color: #f9f9f9; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>⏰ Recordatorio</h1>
        </div>
        <div class="content">
            <p>Hola <strong>{user_name}</strong>,</p>
            <p>Este es un recordatorio de tu cita:</p>
            <ul>
                <li><strong>Fecha:</strong> {appointment_date}</li>
                <li><strong>Hora:</strong> {appointment_time}</li>
            </ul>
            <p>Por favor, no olvides asistir.</p>
        </div>
    </div>
</body>
</html>
"""
            
            msg.attach(MIMEText(text_content, 'plain'))
            msg.attach(MIMEText(html_content, 'html'))
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            return True
            
        except Exception as e:
            print(f"❌ Error al enviar recordatorio: {str(e)}")
            return False


# Singleton instance
email_service = EmailService()

