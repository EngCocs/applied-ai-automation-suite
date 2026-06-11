from flask import Blueprint, request, jsonify
from services.prolog_service import agregar_sintoma, agregar_falla

kb_bp = Blueprint('kb', __name__)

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
