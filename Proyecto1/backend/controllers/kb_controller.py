from flask import Blueprint, request, jsonify
from services.prolog_service import (
    agregar_sintoma,
    agregar_falla,
    eliminar_sintoma_kb,
    eliminar_falla_kb,
    editar_falla_kb,
    obtener_fallas_conocidas,
    editar_sintoma_kb,
    obtener_todas_fallas_completas,
    obtener_reglas_usuario,
    agregar_regla_kb,
    eliminar_regla_kb,
    editar_regla_kb
)

kb_bp = Blueprint('kb', __name__)

@kb_bp.route('/falla', methods=['GET'])
def get_fallas():
    # Ahora enviamos objetos completos con todos los datos
    fallas = obtener_todas_fallas_completas()
    if fallas is not None:
        return jsonify({"fallas": fallas}), 200
    return jsonify({"error": "No se pudieron obtener las fallas"}), 500

@kb_bp.route('/sintoma', methods=['POST'])
def post_sintoma():
    datos = request.get_json() or {}
    sintoma = datos.get('sintoma')
    
    if not sintoma:
        return jsonify({"error": "El campo 'sintoma' es requerido"}), 400
        
    resultado = agregar_sintoma(sintoma)
    if resultado.get("success"):
        return jsonify(resultado), 201
    return jsonify(resultado), 500

@kb_bp.route('/falla', methods=['POST'])
def post_falla():
    datos = request.get_json() or {}
    falla = datos.get('falla')
    sintomas = datos.get('sintomas')
    recomendacion = datos.get('recomendacion')
    
    if not falla or not sintomas or not recomendacion:
        return jsonify({"error": "Faltan campos requeridos: falla, sintomas, recomendacion"}), 400
        
    if not isinstance(sintomas, list):
        return jsonify({"error": "El campo 'sintomas' debe ser una lista"}), 400
        
    resultado = agregar_falla(falla, sintomas, recomendacion)
    if resultado.get("success"):
        return jsonify(resultado), 201
    return jsonify(resultado), 500
@kb_bp.route('/sintoma/<nombre>', methods=['DELETE'])
def delete_sintoma(nombre):
    resultado = eliminar_sintoma_kb(nombre)
    if resultado.get("success"):
        return jsonify(resultado), 200
    return jsonify(resultado), 500

@kb_bp.route('/falla/<nombre>', methods=['DELETE'])
def delete_falla(nombre):
    resultado = eliminar_falla_kb(nombre)
    if resultado.get("success"):
        return jsonify(resultado), 200
    return jsonify(resultado), 500

@kb_bp.route('/falla/<nombre>', methods=['PUT'])
def put_falla(nombre):
    datos = request.get_json() or {}
    nuevo_nombre = datos.get('nuevo_nombre', nombre) 
    sintomas = datos.get('sintomas')
    recomendacion = datos.get('recomendacion')
    
    if not sintomas or not recomendacion:
        return jsonify({"error": "Faltan campos requeridos: sintomas, recomendacion"}), 400
        
    if not isinstance(sintomas, list):
        return jsonify({"error": "El campo 'sintomas' debe ser una lista"}), 400
        
    # Enviar el nombre viejo y el nombre nuevo
    resultado = editar_falla_kb(nombre, nuevo_nombre, sintomas, recomendacion)
    if resultado.get("success"):
        return jsonify(resultado), 200
    return jsonify(resultado), 500

@kb_bp.route('/sintoma/<nombre>', methods=['PUT'])
def put_sintoma(nombre):
    datos = request.get_json() or {}
    nuevo_nombre = datos.get('nuevo_nombre')
    if not nuevo_nombre:
        return jsonify({"error": "Falta el nuevo nombre"}), 400
        
    resultado = editar_sintoma_kb(nombre, nuevo_nombre)
    if resultado.get("success"):
        return jsonify(resultado), 200
    return jsonify(resultado), 500


@kb_bp.route('/regla', methods=['GET'])
def get_reglas():
    reglas = obtener_reglas_usuario()
    if reglas is not None:
        return jsonify({"reglas": reglas}), 200
    return jsonify({"error": "No se pudieron obtener las reglas"}), 500


@kb_bp.route('/regla', methods=['POST'])
def post_regla():
    datos = request.get_json() or {}
    nombre = datos.get('nombre')
    sintomas = datos.get('sintomas')
    recomendacion = datos.get('recomendacion')
    
    if not nombre or not sintomas or not recomendacion:
        return jsonify({"error": "Faltan campos requeridos: nombre, sintomas, recomendacion"}), 400
        
    if not isinstance(sintomas, list):
        return jsonify({"error": "El campo 'sintomas' debe ser una lista"}), 400
        
    resultado = agregar_regla_kb(nombre, sintomas, recomendacion)
    if resultado.get("success"):
        return jsonify(resultado), 201
    return jsonify(resultado), 500


@kb_bp.route('/regla/<nombre>', methods=['DELETE'])
def delete_regla(nombre):
    resultado = eliminar_regla_kb(nombre)
    if resultado.get("success"):
        return jsonify(resultado), 200
    return jsonify(resultado), 500


@kb_bp.route('/regla/<nombre>', methods=['PUT'])
def put_regla(nombre):
    datos = request.get_json() or {}
    sintomas = datos.get('sintomas')
    recomendacion = datos.get('recomendacion')
    
    if not sintomas or not recomendacion:
        return jsonify({"error": "Faltan campos requeridos: sintomas, recomendacion"}), 400
        
    if not isinstance(sintomas, list):
        return jsonify({"error": "El campo 'sintomas' debe ser una lista"}), 400
        
    resultado = editar_regla_kb(nombre, sintomas, recomendacion)
    if resultado.get("success"):
        return jsonify(resultado), 200
    return jsonify(resultado), 500

