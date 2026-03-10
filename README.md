# ChatBox WhatsApp - Agendamiento de Citas

Chatbot de WhatsApp para agendamiento de citas con integración de correo electrónico usando **WhatsApp Web**.

## Características

- 🤖 **Chatbot automático** via WhatsApp Web (Selenium)
- 📅 **Gestión de citas** con validación de disponibilidad
- 👥 **Registro de usuarios** (nombre, teléfono, dirección, correo)
- 📧 **Envío de citas por correo electrónico** (SMTP)
- ✅ **Validación de horarios** para evitar conflictos
- 🔗 **API REST** completa con Flask

## Requisitos Previos

1. **Python 3.8+** instalado
2. **Google Chrome** instalado (para Selenium)
3. **Cuenta de WhatsApp** escaneada en WhatsApp Web
4. **Cuenta de Gmail** (para envío de emails) o servidor SMTP

## Estructura del Proyecto

```
Chat_Box_Wp/
├── app.py                    # Aplicación principal Flask
├── config.py                 # Configuraciones
├── models.py                 # Modelos de base de datos
├── requirements.txt          # Dependencias Python
├── .env                      # Variables de entorno
├── routes/
│   ├── whatsapp.py          # Rutas de WhatsApp Web
│   ├── appointments.py      # API de citas
│   └── users.py            # API de usuarios
├── services/
│   ├── email_service.py     # Servicio de email
│   ├── validation_service.py # Validación de citas
│   └── whatsapp_service.py  # Lógica del chatbot + Selenium
├── templates/
│   └── email_template.html  # Plantilla de email
└── database/
    └── init_db.py          # Inicialización de BD
```

## Instalación

### 1. Clonar o crear el proyecto

Copia todos los archivos del proyecto a tu directorio.

### 2. Crear entorno virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Edita el archivo `.env` con tus credenciales:

```env
# Flask
SECRET_KEY=tu-secret-key-aqui
DEBUG=True

# WhatsApp Web
WHATSAPP_HEADLESS=False

# Email (Gmail)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=tu_email@gmail.com
SMTP_PASSWORD=tu_app_password
EMAIL_FROM=tu_email@gmail.com

# Nota: Para Gmail, necesitas una App Password
# Habilita 2FA y crea una App Password en: https://myaccount.google.com/apppasswords
```

### 5. Inicializar la base de datos

```bash
python database/init_db.py
```

O simplemente ejecuta la aplicación:

```bash
python app.py
```

## Ejecución

### 1. Iniciar el servidor Flask

```bash
python app.py
```

El servidor estará disponible en `http://localhost:5000`

### 2. Iniciar WhatsApp Web

Abre otra terminal o usa Postman/curl:

```bash
curl -X POST http://localhost:5000/api/whatsapp/start \
  -H "Content-Type: application/json" \
  -d '{"headless": false}'
```

Esto abrirá una ventana del navegador con WhatsApp Web. **Escanea el código QR** con tu WhatsApp.

### 3. Usar el Chatbot

Una vez conectado WhatsApp Web, cualquier mensaje que llegue será procesado automáticamente por el chatbot.

## API Endpoints

### WhatsApp Web

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/whatsapp/start` | Iniciar WhatsApp Web |
| POST | `/api/whatsapp/stop` | Detener WhatsApp Web |
| POST | `/api/whatsapp/send mensaje |
| POST` | Proatsapp/test/message` | Enviar | `/api/whbar mensaje |
| GET | `/api/whatsapp/status` | Estado de WhatsApp |

 | Descripción |
### Citas

|--------|----------|-------------|
| GET | `/api/| Método | Endpointappointments/` | Listar todas las citas |
| POST | `/api/appointments/` | Crear cita |
| GET | `/api/appointments/<id>` | Obtener cita |
| PUT | `/api/appointments/<id>` | Actualizar cita |
| DELETE | `/api/appointments/<id>` | Cancelar cita |

### Usuarios

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/users/` | Listar usuarios |
| POST | `/api/users/` | Crear usuario |
| GET | `/api/users/<id>` | Obtener usuario |
| PUT | `/api/users/<id>` | Actualizar usuario |
| DELETE | `/api/users/<id>` | Eliminar usuario |

## Flujo del Chatbot

El chatbot guía al usuario a través de:

1. **Saludo** → El usuario escribe "Hola"
2. **Nombre** → Pide el nombre completo
3. **Teléfono** → Pide el número de teléfono
4. **Dirección** → Pide la dirección (opcional)
5. **Email** → Pide el correo electrónico
6. **Fecha** → Pide la fecha de la cita (YYYY-MM-DD)
7. **Hora** → Muestra horarios disponibles
8. **Confirmación** → Pide confirmar la cita
9. **Email** → Envía confirmación por correo

## Ejemplo de Uso

### Iniciar WhatsApp Web

```bash
curl -X POST http://localhost:5000/api/whatsapp/start \
  -H "Content-Type: application/json" \
  -d '{"headless": false}'
```

### Probar el chatbot (sin WhatsApp real)

```bash
curl -X POST http://localhost:5000/api/whatsapp/test/message \
  -H "Content-Type: application/json" \
  -d '{
    "from": "+1234567890",
    "message": "Hola"
  }'
```

Respuesta esperada:
```json
{
  "success": true,
  "from": "+1234567890",
  "message_received": "Hola",
  "response": "¡Hola! 👋\n\nBienvenido al servicio de agendamiento de citas por WhatsApp.\n\nPara continuar, por favor dime tu *nombre completo*."
}
```

### Crear usuario

```bash
curl -X POST http://localhost:5000/api/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+1234567890",
    "name": "Juan Pérez",
    "email": "juan@ejemplo.com",
    "address": "Calle Principal 123"
  }'
```

## Solución de Problemas

### "Chrome not found"
Asegúrate de tener Google Chrome instalado.

### "WhatsApp Web no conecta"
- Verifica tu conexión a internet
- Intenta con `headless: false` para ver el navegador
- Puede que necesites actualizar Chrome

### "Error al enviar email"
- Verifica las credenciales SMTP en `.env`
- Para Gmail, usa **App Password**, no tu contraseña normal

## Notas Importantes

- WhatsApp Web requiere que el navegador permanezca abierto
- La sesión de WhatsApp se mantiene mientras corra la aplicación
- Si WhatsApp Web se desconecta, llama `/api/whatsapp/start` nuevamente
- Para producción, considera usar un servidor VPS con pantalla virtual

## Licencia

MIT License

