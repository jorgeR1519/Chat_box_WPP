"""
Servicio de WhatsApp usando Selenium con WhatsApp Web
"""
import json
import time
import threading
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

from models import User, Appointment, ConversationState, db
from services.email_service import email_service
from services.validation_service import validation_service
from config import Config


class WhatsAppWeb:
    """Clase para manejar WhatsApp Web con Selenium"""
    
    def __init__(self):
        self.driver = None
        self.is_running = False
        self.message_callback = None
        self._lock = threading.Lock()
    
    def start(self, headless=False, callback=None):
        """
        Inicia el navegador con WhatsApp Web
        
        Args:
            headless: Si True, ejecuta el navegador sin interfaz gráfica
            callback: Función a llamar cuando llega un nuevo mensaje
        """
        with self._lock:
            if self.is_running:
                print("⚠️ WhatsApp Web ya está corriendo")
                return True
            
            try:
                print("🚀 Iniciando WhatsApp Web...")
                
                # Configurar opciones de Chrome
                chrome_options = Options()
                if headless:
                    chrome_options.add_argument('--headless')
                
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--disable-dev-shm-usage')
                chrome_options.add_argument('--disable-gpu')
                chrome_options.add_argument('--window-size=1280,720')
                chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
                chrome_options.add_argument('--lang=es')
                
                # Agregar preferencias para evitar popup de notificaciones
                prefs = {
                    "profile.default_content_setting_values.notifications": 2,
                    "profile.managed_default_content_settings.images": 2  # Optimizar carga
                }
                chrome_options.add_experimental_option("prefs", prefs)
                
                # Inicializar driver
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
                
                # Abrir WhatsApp Web
                self.driver.get("https://web.whatsapp.com")
                
                print("📱 Por favor escanea el código QR con tu WhatsApp")
                print("⏳ Esperando autenticación...")
                
                # Esperar a que cargue el chat
                WebDriverWait(self.driver, 120).until(
                    EC.presence_of_element_located((By.ID, "side"))
                )
                
                print("✅ ¡WhatsApp Web conectado!")
                self.is_running = True
                self.message_callback = callback
                
                # Iniciar hilo para monitorear mensajes
                self._start_message_listener()
                
                return True
                
            except Exception as e:
                print(f"❌ Error al iniciar WhatsApp Web: {str(e)}")
                self.stop()
                return False
    
    def _start_message_listener(self):
        """Inicia el hilo para escuchar mensajes"""
        def listen():
            last_messages = []
            while self.is_running:
                try:
                    # Buscar elementos de mensajes no leídos
                    unread = self.driver.find_elements(By.CSS_SELECTOR, ".ggj6br6 ._amk4")
                    
                    for elem in unread:
                        try:
                            # Obtener el chat no leído
                            elem.click()
                            time.sleep(1)
                            
                            # Obtener mensajes nuevos
                            messages = self.driver.find_elements(By.CSS_SELECTMENT, 
                                ".message-_IveB ._amk5 ._amk7")
                            
                            for msg in messages[-5:]:  # Últimos 5 mensajes
                                text = msg.text.strip()
                                if text and text != last_messages[-1] if last_messages else True:
                                    if self.message_callback:
                                        self.message_callback(text)
                                    last_messages.append(text)
                                    
                        except Exception:
                            pass
                            
                    time.sleep(3)  # Esperar 3 segundos entre verificaciones
                    
                except Exception as e:
                    print(f"⚠️ Error en listener: {str(e)}")
                    time.sleep(5)
        
        listener_thread = threading.Thread(target=listen, daemon=True)
        listener_thread.start()
    
    def send_message(self, phone_or_name, message):
        """
        Envía un mensaje a un contacto
        
        Args:
            phone_or_name: Número de teléfono o nombre del contacto
            message: Mensaje a enviar
            
        Returns:
            bool: True si se envió correctamente
        """
        if not self.is_running or not self.driver:
            print("⚠️ WhatsApp Web no está conectado")
            return False
        
        try:
            # Buscar el chat
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "#side ._2_1wS ._1vCVp"))
            )
            search_box.clear()
            search_box.send_keys(phone_or_name)
            time.sleep(1)
            
            # Click en el primer resultado
            first_result = self.driver.find_element(By.CSS_SELECTOR, "._1goVk")
            first_result.click()
            time.sleep(1)
            
            # Escribir mensaje
            message_box = self.driver.find_element(By.CSS_SELECTOR, 
                "#main footer ._1EUuy ._13NKp")
            message_box.click()
            message_box.send_keys(message)
            time.sleep(0.5)
            
            # Enviar con Enter
            message_box.send_keys("\n")
            time.sleep(1)
            
            print(f"✅ Mensaje enviado a {phone_or_name}")
            return True
            
        except Exception as e:
            print(f"❌ Error al enviar mensaje: {str(e)}")
            return False
    
    def send_to_phone(self, phone, message):
        """
        Envía un mensaje a un número de teléfono
        """
        # WhatsApp usa formato: https://wa.me/NUMBER?text=MESSAGE
        try:
            # Codificar el mensaje
            from urllib.parse import quote
            encoded_message = quote(message)
            
            # Construir URL
            url = f"https://web.whatsapp.com/send?phone={phone}&text={encoded_message}"
            self.driver.get(url)
            time.sleep(2)
            
            # Click en enviar
            send_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "._1EUuy span[data-icon='send']"))
            )
            send_button.click()
            time.sleep(1)
            
            return True
            
        except Exception as e:
            print(f"❌ Error al enviar a teléfono: {str(e)}")
            return False
    
    def stop(self):
        """Detiene el navegador"""
        with self._lock:
            self.is_running = False
            if self.driver:
                try:
                    self.driver.quit()
                except:
                    pass
                self.driver = None
            print("🛑 WhatsApp Web detenido")


class WhatsAppService:
    """Servicio para manejar mensajes de WhatsApp y el flujo de conversación"""
    
    def __init__(self):
        self.whatsapp = WhatsAppWeb()
        self.is_listening = False
    
    def start_whatsapp(self, headless=False):
        """Inicia WhatsApp Web"""
        return self.whatsapp.start(headless=headless, callback=self.handle_incoming_message)
    
    def stop_whatsapp(self):
        """Detiene WhatsApp Web"""
        self.whatsapp.stop()
    
    def send_message(self, to, message):
        """Envía un mensaje"""
        return self.whatsapp.send_to_phone(to, message)
    
    def get_conversation_state(self, phone):
        """Obtiene o crea el estado de conversación para un teléfono"""
        state = ConversationState.query.filter_by(phone=phone).first()
        
        if not state:
            state = ConversationState(
                phone=phone,
                step='greeting',
                user_data='{}'
            )
            db.session.add(state)
            db.session.commit()
        
        return state
    
    def update_conversation_state(self, phone, step, user_data=None):
        """Actualiza el estado de la conversación"""
        state = self.get_conversation_state(phone)
        state.step = step
        
        if user_data:
            existing_data = json.loads(state.user_data) if state.user_data else {}
            existing_data.update(user_data)
            state.user_data = json.dumps(existing_data)
        
        db.session.commit()
        return state
    
    def get_user_data_from_state(self, phone):
        """Obtiene los datos del usuario del estado de conversación"""
        state = self.get_conversation_state(phone)
        return json.loads(state.user_data) if state.user_data else {}
    
    def process_message(self, from_phone, message):
        """
        Procesa un mensaje entrante y genera una respuesta.
        """
        phone = from_phone.replace('whatsapp:', '').replace('+', '').strip()
        
        state = self.get_conversation_state(phone)
        user_data = self.get_user_data_from_state(phone)
        
        step = state.step
        
        if step == 'greeting':
            return self._handle_greeting(phone, message, user_data)
        
        elif step == 'name':
            return self._handle_name(phone, message, user_data)
        
        elif step == 'phone':
            return self._handle_phone(phone, message, user_data)
        
        elif step == 'address':
            return self._handle_address(phone, message, user_data)
        
        elif step == 'email':
            return self._handle_email(phone, message, user_data)
        
        elif step == 'date':
            return self._handle_date(phone, message, user_data)
        
        elif step == 'time':
            return self._handle_time(phone, message, user_data)
        
        elif step == 'confirm':
            return self._handle_confirm(phone, message, user_data)
        
        else:
            self.update_conversation_state(phone, 'greeting')
            return self._handle_greeting(phone, message, user_data)
    
    def _handle_greeting(self, phone, message, user_data):
        """Maneja el paso de saludo"""
        self.update_conversation_state(phone, 'name', user_data)
        
        return """¡Hola! 👋

Bienvenido al servicio de agendamiento de citas por WhatsApp.

Para continuar, por favor dime tu *nombre completo*."""

    def _handle_name(self, phone, message, user_data):
        """Maneja el paso de obtener el nombre"""
        name = message.strip()
        
        if len(name) < 2:
            return "Por favor, ingresa un nombre válido (al menos 2 caracteres)."
        
        user_data['name'] = name
        self.update_conversation_state(phone, 'phone', user_data)
        
        return f"""¡Gracias, {name}! 🙏

Ahora, por favor ingresa tu *número de teléfono* (por ejemplo: +1234567890)"""

    def _handle_phone(self, phone, message, user_data):
        """Maneja el paso de obtener el teléfono"""
        phone_input = message.strip().replace(' ', '').replace('-', '')
        
        if len(phone_input) < 8:
            return "Por favor, ingresa un número de teléfono válido."
        
        existing_user = User.query.filter_by(phone=phone_input).first()
        
        if existing_user:
            user_data['user_id'] = existing_user.id
            user_data['phone'] = phone_input
            user_data['name'] = existing_user.name
            user_data['address'] = existing_user.address or ''
            user_data['email'] = existing_user.email
            
            self.update_conversation_state(phone, 'date', user_data)
            
            return f"""¡Bienvenido de nuevo, {existing_user.name}! 👋

Ya te tenemos registrado en nuestro sistema.

Ahora, por favor ingresa la *fecha* de tu cita (formato: YYYY-MM-DD, por ejemplo: 2024-12-25)

📅 *Nota*: Solo puedes agendar citas para los próximos 60 días."""
        
        user_data['phone'] = phone_input
        self.update_conversation_state(phone, 'address', user_data)
        
        return "Perfecto. 📱\n\nAhora, por favor ingresa tu *dirección* (opcional, puedes escribir 'saltear' para omitir):"

    def _handle_address(self, phone, message, user_data):
        """Maneja el paso de obtener la dirección"""
        address = message.strip()
        
        if address.lower() in ['saltear', 'skip', 'omitir', 'ninguno', 'n/a']:
            address = ''
        
        user_data['address'] = address
        self.update_conversation_state(phone, 'email', user_data)
        
        return """Perfecto. 📍

Ahora, por favor ingresa tu *correo electrónico* (por ejemplo: tuemail@ejemplo.com)"""

    def _handle_email(self, phone, message, user_data):
        """Maneja el paso de obtener el email"""
        email = message.strip().lower()
        
        if '@' not in email or '.' not in email:
            return "Por favor, ingresa un correo electrónico válido."
        
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return "Este correo electrónico ya está registrado. Por favor, usa otro correo o contacta soporte."
        
        user_data['email'] = email
        self.update_conversation_state(phone, 'date', user_data)
        
        next_date = validation_service.get_next_available_date()
        
        return f"""¡Excelente! 📧

Tus datos han sido registrados.

Ahora, por favor ingresa la *fecha* deseada para tu cita:

📅 *Formato*: YYYY-MM-DD (ejemplo: {next_date})
📆 *Nota*: Solo atendemos de lunes a sábado."""

    def _handle_date(self, phone, message, user_data):
        """Maneja el paso de obtener la fecha"""
        date_input = message.strip()
        
        is_valid, message_text = validation_service.is_valid_date(date_input)
        
        if not is_valid:
            next_date = validation_service.get_next_available_date()
            return f"{message_text}\n\n📅 Prueba con una fecha como: {next_date}"
        
        user_data['date'] = date_input
        
        available_slots = validation_service.get_available_slots(date_input)
        
        if not available_slots:
            self.update_conversation_state(phone, 'greeting')
            return """Lo sentimos, no hay horarios disponibles para esta fecha. 
Por favor, inicia nuevamente y elige otra fecha."""
        
        slots_text = '\n'.join([f"• {slot}" for slot in available_slots])
        
        user_data['available_slots'] = available_slots
        self.update_conversation_state(phone, 'time', user_data)
        
        return f"""📅 Fecha seleccionada: {date_input}

Los horarios disponibles son:

{slots_text}

Por favor, ingresa el *horario* que prefieras (por ejemplo: 10:00)"""

    def _handle_time(self, phone, message, user_data):
        """Maneja el paso de obtener la hora"""
        time_input = message.strip()
        
        available_slots = user_data.get('available_slots', [])
        
        if time_input not in available_slots:
            slots_text = '\n'.join([f"• {slot}" for slot in available_slots])
            return f"""⚠️ Horario no disponible o inválido.

Los horarios disponibles son:

{slots_text}

Por favor, elige uno de los horarios listados."""
        
        user_data['time'] = time_input
        self.update_conversation_state(phone, 'confirm', user_data)
        
        name = user_data.get('name', 'Cliente')
        date = user_data.get('date', '')
        
        return f"""📋 *Resumen de tu cita*

👤 Nombre: {name}
📱 Teléfono: {user_data.get('phone', '')}
📧 Email: {user_data.get('email', '')}
📅 Fecha: {date}
🕐 Hora: {time_input}

¿Confirmas esta cita?
Responde *SI* para confirmar o *NO* para cancelar."""

    def _handle_confirm(self, phone, message, user_data):
        """Maneja la confirmación de la cita"""
        response = message.strip().upper()
        
        if response in ['SI', 'SÍ', 'YES', 'Y', 'CONFIRMAR', '1']:
            return self._create_appointment(phone, user_data)
        
        elif response in ['NO', 'N', 'CANCELAR', '0']:
            self.update_conversation_state(phone, 'greeting')
            return """❌ Cita cancelada.

Si deseas agendar una nueva cita, simplemente escribe *Hola* para comenzar de nuevo."""
        
        else:
            return """Por favor, responde *SI* para confirmar o *NO* para cancelar."""

    def _create_appointment(self, phone, user_data):
        """Crea la cita en la base de datos"""
        try:
            name = user_data.get('name')
            phone_num = user_data.get('phone')
            email = user_data.get('email')
            address = user_data.get('address', '')
            date_str = user_data.get('date')
            time_str = user_data.get('time')
            
            user = User.query.filter_by(phone=phone_num).first()
            
            if not user:
                user = User(
                    phone=phone_num,
                    name=name,
                    email=email,
                    address=address
                )
                db.session.add(user)
                db.session.flush()
            
            appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            
            appointment = Appointment(
                user_id=user.id,
                date=appointment_date,
                time=time_str,
                status='confirmed',
                description='Cita agendada por WhatsApp'
            )
            db.session.add(appointment)
            db.session.commit()
            
            email_sent = email_service.send_appointment_confirmation(
                user_email=email,
                user_name=name,
                appointment_date=date_str,
                appointment_time=time_str
            )
            
            self.update_conversation_state(phone, 'greeting')
            
            confirmation_msg = f"""✅ *¡Cita Confirmada!*

📅 Fecha: {date_str}
🕐 Hora: {time_str}

👤 Nombre: {name}
📧 Email: {email}

Se ha enviado una confirmación a tu correo electrónico.

¡Gracias por confiar en nosotros! 🎉

Para agendar otra cita, escribe *Hola*."""

            return confirmation_msg
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error al crear cita: {str(e)}")
            return """⚠️ Lo sentimos, occurred occurred un error al procesar tu cita. 

Por favor, intenta nuevamente escribiendo *Hola*."""

    def handle_incoming_message(self, from_phone, message):
        """
        Maneja mensajes entrantes de WhatsApp (entry point).
        """
        if message.strip().upper() in ['HOLA', 'HI', 'START', 'INICIO', 'MENÚ', 'MENU']:
            phone = from_phone.replace('whatsapp:', '').replace('+', '').strip()
            self.update_conversation_state(phone, 'greeting')
            return self._handle_greeting(phone, message, {})
        
        return self.process_message(from_phone, message)


# Singleton instance
whatsapp_service = WhatsAppService()

