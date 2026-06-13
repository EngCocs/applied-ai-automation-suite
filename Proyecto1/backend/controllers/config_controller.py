import os
import json
from flask import Blueprint, request, jsonify

config_bp = Blueprint('config_bp', __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, 'data', 'config.json')

def _leer_config():
    if not os.path.exists(CONFIG_PATH):
        os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
        default_config = {
            "bot_activo": True,
            "token": "",
            "chat_id": "",
            "mensaje_bienvenida": "¡Hola! Soy Doctor Byte. Envía tus síntomas separados por comas y los diagnosticaré.",
            "mensaje_fallo": "No pude encontrar un diagnóstico con esos síntomas. Por favor revisa la ortografía."
        }
        with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=4, ensure_ascii=False)
        return default_config
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}

def _escribir_config(datos):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)

@config_bp.route('/config', methods=['GET'])
def get_config():
    configuracion = _leer_config()
    return jsonify(configuracion), 200

@config_bp.route('/config', methods=['POST'])
def post_config():
    datos = request.get_json() or {}
    configuracion = _leer_config()
    
    # Actualizar campos
    if 'bot_activo' in datos:
        configuracion['bot_activo'] = bool(datos['bot_activo'])
    if 'token' in datos:
        configuracion['token'] = str(datos['token']).strip()
    if 'chat_id' in datos:
        configuracion['chat_id'] = str(datos['chat_id']).strip()
    if 'mensaje_bienvenida' in datos:
        configuracion['mensaje_bienvenida'] = str(datos['mensaje_bienvenida']).strip()
    if 'mensaje_fallo' in datos:
        configuracion['mensaje_fallo'] = str(datos['mensaje_fallo']).strip()
        
    _escribir_config(configuracion)
    return jsonify({"success": True, "message": "Configuración guardada correctamente", "config": configuracion}), 200
