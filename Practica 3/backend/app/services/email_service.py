import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

from app.core.config import settings

logger = logging.getLogger(__name__)

class EmailService:
    """
    Servicio de envío de correos electrónicos mediante SMTP y TLS.
    Diseñado para interactuar con servidores de correo como Gmail o similares.
    """

    def send_report_email(
        self, 
        to_email: str, 
        subject: str, 
        body_html: str, 
        file_bytes: bytes, 
        filename: str, 
        mime_type: str, 
        mime_subtype: str
    ) -> bool:
        """
        Envía un correo electrónico con un reporte adjunto.
        """
        logger.info(f"[EmailService] Preparando correo para {to_email} con archivo adjunto: {filename}")
        
        # Validar contraseña SMTP en entorno
        if not settings.SMTP_PASSWORD:
            logger.warning(
                "[EmailService] No se puede enviar correo electrónico porque 'SMTP_PASSWORD' no está configurada "
                "en las variables de entorno/archivo .env."
            )
            return False

        try:
            # Crear el mensaje multipart
            msg = MIMEMultipart()
            msg['From'] = settings.SMTP_FROM
            msg['To'] = to_email
            msg['Subject'] = subject

            # Adjuntar cuerpo en formato HTML
            msg.attach(MIMEText(body_html, 'html'))

            # Crear y codificar la sección del archivo adjunto
            part = MIMEBase(mime_type, mime_subtype)
            part.set_payload(file_bytes)
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename="{filename}"'
            )
            msg.attach(part)

            # Establecer conexión y enviar usando TLS
            logger.info(f"[EmailService] Conectando al servidor SMTP {settings.SMTP_HOST}:{settings.SMTP_PORT}...")
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
            server.starttls()  # Seguridad TLS
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.SMTP_FROM, to_email, msg.as_string())
            server.quit()
            
            logger.info("[EmailService] Correo electrónico enviado con éxito.")
            return True

        except Exception as e:
            logger.error(f"[EmailService] Error al enviar el correo SMTP: {str(e)}")
            return False

email_service = EmailService()
