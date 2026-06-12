import json
import os
import datetime
import uuid

# Ruta al archivo de almacenamiento
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORIAL_PATH = os.path.join(BASE_DIR, 'data', 'historial.json')

def _leer_archivo():
    if not os.path.exists(HISTORIAL_PATH):
        os.makedirs(os.path.dirname(HISTORIAL_PATH), exist_ok=True)
        with open(HISTORIAL_PATH, 'w', encoding='utf-8') as f:
            json.dump([], f)
        return []
    try:
        with open(HISTORIAL_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []

def _escribir_archivo(datos):
    os.makedirs(os.path.dirname(HISTORIAL_PATH), exist_ok=True)
    with open(HISTORIAL_PATH, 'w', encoding='utf-8') as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)

def crear_registro(sintomas, falla, recomendacion, usuario_telegram="Web_Admin"):
    registros = _leer_archivo()
    nuevo_registro = {
        "id": str(uuid.uuid4()),
        "fecha": datetime.datetime.now().isoformat(),
        "usuario_telegram": usuario_telegram,
        "sintomas": sintomas,
        "falla": falla,
        "recomendacion": recomendacion,
        "estado": "Pendiente"
    }
    registros.append(nuevo_registro)
    _escribir_archivo(registros)
    return nuevo_registro

def obtener_todos():
    return _leer_archivo()

def actualizar_estado(id, nuevo_estado):
    registros = _leer_archivo()
    encontrado = False
    for r in registros:
        if r["id"] == id:
            r["estado"] = nuevo_estado
            encontrado = True
            break
    if encontrado:
        _escribir_archivo(registros)
    return encontrado

def eliminar_registro(id):
    registros = _leer_archivo()
    longitud_inicial = len(registros)
    registros = [r for r in registros if r["id"] != id]
    if len(registros) < longitud_inicial:
        _escribir_archivo(registros)
        return True
    return False
