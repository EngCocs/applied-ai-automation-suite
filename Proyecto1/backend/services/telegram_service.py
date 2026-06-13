import os
import time
import json
import requests
import threading
from services.prolog_service import obtener_diagnostico
from services.historial_service import crear_registro

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, 'data', 'config.json')

def _obtener_config_dinamica():
    default_config = {
        "bot_activo": True,
        "token": os.environ.get('TELEGRAM_BOT_TOKEN', ''),
        "chat_id": os.environ.get('TELEGRAM_CHAT_ID', ''),
        "mensaje_bienvenida": "¡Hola! Soy Doctor Byte . Envía tus síntomas separados por comas (ej. pantalla_azul, se_apaga_solo) y diagnosticaré tu PC.",
        "mensaje_fallo": "No pude encontrar un diagnóstico con esos síntomas. Intenta con otros o revisa la ortografía."
    }
    if not os.path.exists(CONFIG_PATH):
        return default_config
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Asegurar fallback para llaves faltantes
            for k, v in default_config.items():
                if k not in data:
                    data[k] = v
            return data
    except Exception:
        return default_config

def send_message(token, chat_id, text):
    """Envía un mensaje de vuelta al usuario usando la API pura de Telegram"""
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text
    }
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print(f"Error al enviar mensaje a Telegram: {e}")

def _polling_loop():
    """Ciclo infinito en segundo plano para escuchar a Telegram"""
    print("[Telegram] Hilo de polling iniciado...")
    offset = None 

    while True:
        try:
            config = _obtener_config_dinamica()
            
            # Cargar dinámicamente configuraciones
            token = config.get("token")
            bot_activo = config.get("bot_activo", True)
            
            if not bot_activo or not token or token == "123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ_mocktoken" or not token.strip():
                # Si está inactivo o usa token simulado, dormir y continuar
                time.sleep(5)
                continue
                
            url = f"https://api.telegram.org/bot{token}/getUpdates"
            params = {"timeout": 30}
            if offset:
                params["offset"] = offset

            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                
                for item in data.get("result", []):
                    offset = item["update_id"] + 1
                    
                    message = item.get("message", {})
                    text = message.get("text")
                    chat_id = message.get("chat", {}).get("id")
                    
                    # Extraer de forma segura el usuario de Telegram
                    from_data = message.get("from", {})
                    user = from_data.get("username") or from_data.get("first_name") or "UsuarioTelegram"
                    
                    if text and chat_id:
                        if text.startswith("/start"):
                            welcome = config.get("mensaje_bienvenida")
                            send_message(token, chat_id, welcome)
                        else:
                            sintomas_lista = [s.strip().lower() for s in text.split(",")]
                            resultado = obtener_diagnostico(sintomas_lista)
                            
                            if resultado:
                                falla = resultado.get("falla", "Desconocida")
                                recomendacion = resultado.get("recomendacion", "")
                                
                                # Pasamos el usuario de Telegram capturado
                                crear_registro(sintomas_lista, falla, recomendacion, usuario_telegram=user)
                                
                                respuesta = f" *Diagnóstico:* {falla}\n\n *Recomendación:* {recomendacion}"
                            else:
                                respuesta = config.get("mensaje_fallo")
                            
                            send_message(token, chat_id, respuesta)
                            
        except Exception as e:
            print(f"[Telegram] Error en el ciclo del bot: {e}")
            time.sleep(5)
        
        # Pausa corta
        time.sleep(1)

def iniciar_bot_en_background():
    """Lanza el ciclo de polling en un hilo separado (daemon) para no bloquear Flask."""
    hilo = threading.Thread(target=_polling_loop, daemon=True)
    hilo.start()