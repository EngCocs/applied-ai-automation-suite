from flask import Blueprint, jsonify, request
from services import historial_service

historial_bp = Blueprint('historial', __name__)

@historial_bp.route('/historial', methods=['GET'])
def obtener_historial():
    return jsonify(historial_service.obtener_todos()), 200

@historial_bp.route('/historial', methods=['POST'])
def crear_historial():
    datos = request.get_json() or {}
    sintomas = datos.get('sintomas')
    falla = datos.get('falla')
    recomendacion = datos.get('recomendacion')
    
    if not sintomas or not falla or not recomendacion:
        return jsonify({"error": "Faltan campos obligatorios: sintomas, falla, recomendacion"}), 400
        
    nuevo_registro = historial_service.crear_registro(sintomas, falla, recomendacion)
    return jsonify(nuevo_registro), 201

@historial_bp.route('/historial/<id>', methods=['PUT'])
def actualizar_estado_historial(id):
    datos = request.get_json() or {}
    nuevo_estado = datos.get('estado')
    
    if not nuevo_estado:
        return jsonify({"error": "El campo 'estado' es obligatorio"}), 400
        
    exito = historial_service.actualizar_estado(id, nuevo_estado)
    if exito:
        return jsonify({"message": "Estado actualizado correctamente"}), 200
    return jsonify({"error": "Registro no encontrado"}), 404

@historial_bp.route('/historial/<id>', methods=['DELETE'])
def eliminar_historial(id):
    exito = historial_service.eliminar_registro(id)
    if exito:
        return jsonify({"message": "Registro eliminado correctamente"}), 200
    return jsonify({"error": "Registro no encontrado"}), 404
