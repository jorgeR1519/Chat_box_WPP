from datetime import datetime, date, timedelta
from models import Appointment, User, db
from config import Config


class ValidationService:
    """Servicio para validar disponibilidad de citas"""
    
    def __init__(self):
        self.business_start_hour = Config.BUSINESS_START_HOUR
        self.business_end_hour = Config.BUSINESS_END_HOUR
        self.appointment_duration = Config.APPOINTMENT_DURATION_MINUTES
        self.time_slots = Config.TIME_SLOTS
    
    def is_valid_date(self, date_str):
        """
        Valida que la fecha proporcionada sea válida.
        
        Args:
            date_str: Fecha en formato YYYY-MM-DD
            
        Returns:
            tuple: (is_valid, message)
        """
        try:
            requested_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            today = date.today()
            
            # No permite citas en el pasado
            if requested_date < today:
                return False, "No puedes agendar citas en fechas pasadas."
            
            # No permite citas más de 60 días en el futuro
            max_future_date = today + timedelta(days=60)
            if requested_date > max_future_date:
                return False, "Solo puedes agendar citas con máximo 60 días de anticipación."
            
            # No permite domingos (0 = Monday, 6 = Sunday)
            if requested_date.weekday() == 6:
                return False, "No atendemos los domingos."
            
            return True, "Fecha válida"
            
        except ValueError:
            return False, "Formato de fecha inválido. Usa el formato YYYY-MM-DD"
    
    def is_valid_time(self, time_str):
        """
        Valida que la hora proporcionada esté dentro del horario de atención.
        
        Args:
            time_str: Hora en formato HH:MM
            
        Returns:
            tuple: (is_valid, message)
        """
        try:
            hour = int(time_str.split(':')[0])
            minute = int(time_str.split(':')[1])
            
            # Verificar que la hora sea un número entero
            if minute not in [0, 30]:
                return False, "Los turnos solo están disponibles cada 30 minutos."
            
            # Verificar horario de atención
            if hour < self.business_start_hour or hour >= self.business_end_hour:
                return False, f"El horario de atención es de {self.business_start_hour}:00 a {self.business_end_hour}:00 horas."
            
            # Verificar que sea una hora válida
            if hour < 0 or hour > 23:
                return False, "Hora inválida."
            
            return True, "Hora válida"
            
        except (ValueError, IndexError):
            return False, "Formato de hora inválido. Usa el formato HH:MM (ejemplo: 09:00)"
    
    def is_slot_available(self, date_str, time_str, exclude_appointment_id=None):
        """
        Verifica si un turno está disponible.
        
        Args:
            date_str: Fecha en formato YYYY-MM-DD
            time_str: Hora en formato HH:MM
            exclude_appointment_id: ID de cita a excluir (para actualizaciones)
            
        Returns:
            tuple: (is_available, message)
        """
        try:
            requested_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            
            # Buscar citas existentes en esa fecha y hora
            query = Appointment.query.filter(
                Appointment.date == requested_date,
                Appointment.time == time_str,
                Appointment.status != 'cancelled'
            )
            
            # Excluir una cita específica si se proporciona
            if exclude_appointment_id:
                query = query.filter(Appointment.id != exclude_appointment_id)
            
            existing_appointment = query.first()
            
            if existing_appointment:
                return False, f"Ya existe una cita programada para el {date_str} a las {time_str}. Por favor, elige otro horario."
            
            return True, "Turno disponible"
            
        except Exception as e:
            return False, f"Error al verificar disponibilidad: {str(e)}"
    
    def get_available_slots(self, date_str):
        """
        Obtiene los turnos disponibles para una fecha específica.
        
        Args:
            date_str: Fecha en formato YYYY-MM-DD
            
        Returns:
            list: Lista de horarios disponibles
        """
        try:
            requested_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            
            # Obtener todas las citas confirmadas para esa fecha
            appointments = Appointment.query.filter(
                Appointment.date == requested_date,
                Appointment.status != 'cancelled'
            ).all()
            
            # Crear set de horarios ocupados
            occupied_slots = {apt.time for apt in appointments}
            
            # Filtrar horarios disponibles
            available_slots = [slot for slot in self.time_slots if slot not in occupied_slots]
            
            return available_slots
            
        except Exception as e:
            print(f"Error al obtener horarios disponibles: {str(e)}")
            return self.time_slots  # Return all slots if error
    
    def validate_appointment(self, date_str, time_str, exclude_appointment_id=None):
        """
        Valida completamente una cita (fecha y hora).
        
        Args:
            date_str: Fecha en formato YYYY-MM-DD
            time_str: Hora en formato HH:MM
            exclude_appointment_id: ID de cita a excluir
            
        Returns:
            tuple: (is_valid, message)
        """
        # Validar fecha
        is_valid_date, date_message = self.is_valid_date(date_str)
        if not is_valid_date:
            return False, date_message
        
        # Validar hora
        is_valid_time, time_message = self.is_valid_time(time_str)
        if not is_valid_time:
            return False, time_message
        
        # Validar disponibilidad
        is_available, availability_message = self.is_slot_available(date_str, time_str, exclude_appointment_id)
        if not is_available:
            return False, availability_message
        
        return True, "Cita válida"
    
    def get_next_available_date(self):
        """
        Obtiene la próxima fecha disponible para agendar.
        
        Returns:
            str: Fecha en formato YYYY-MM-DD
        """
        today = date.today()
        
        for i in range(60):
            check_date = today + timedelta(days=i)
            # Skip Sundays
            if check_date.weekday() == 6:
                continue
            return check_date.strftime('%Y-%m-%d')
        
        return None


# Singleton instance
validation_service = ValidationService()

