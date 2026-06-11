# backend/controllers/bot_controller.py
import os
import time
import requests
from services import bot_service as svc

def send_message(token, chat_id, text):
    """Envía un mensaje de vuelta al usuario usando la API pura de Telegram."""
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text
    }
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print(f"Error al enviar mensaje: {e}")

def start_bot():
    """Ciclo infinito que pregunta a Telegram por mensajes nuevos (Polling Manual)."""
    token = os.environ.get('TELEGRAM_BOT_TOKEN')
    if not token or token == "tu_token_aqui_123456789":
        print("Telegram Bot Token no configurado.")
        return
        
    print("Iniciando bot de Telegram en modo Polling Manual (Sin librerías)...")
    
    # Lleva el control del último mensaje leído para no repetirlos
    offset = None 

    while True:
        try:
            url = f"https://api.telegram.org/bot{token}/getUpdates"
            params = {"timeout": 30}
            if offset:
                params["offset"] = offset

            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                
                for item in data.get("result", []):
                    # Actualizar el offset para el siguiente ciclo
                    offset = item["update_id"] + 1
                    
                    # Extraer datos del mensaje
                    message = item.get("message", {})
                    text = message.get("text")
                    chat_id = message.get("chat", {}).get("id")
                    
                    # Extraer el usuario de Telegram
                    from_data = message.get("from", {})
                    user = from_data.get("username") or from_data.get("first_name") or "UsuarioTelegram"

                    if text and chat_id:
                        if text == "/start":
                            welcome = "¡Hola! Soy tu bot de preguntas frecuentes. Escríbeme tu duda y con gusto te responderé."
                            send_message(token, chat_id, welcome)
                        else:
                            # 1. Pasamos el texto al servicio (que ya tienes programado)
                            # 2. Nos devuelve la respuesta de la Base de Datos
                            response_text = svc.process_message(user, text)
                            
                            # 3. Se la enviamos al usuario
                            send_message(token, chat_id, response_text)
                            
        except Exception as e:
            print(f"Error en el ciclo del bot: {e}")
        
        # Pausa de 1 segundo para no saturar el servidor ni ser bloqueados por Telegram
        time.sleep(1)
