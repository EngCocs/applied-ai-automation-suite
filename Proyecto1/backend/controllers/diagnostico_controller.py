"""
Doctor Byte - Controlador de Diagnóstico
Exposición REST de los endpoints de diagnóstico e información de síntomas.
"""

from flask import Blueprint, request, jsonify
from services.prolog_service import obtener_diagnostico, obtener_sintomas_conocidos

# ------------------------------------------------------------
#  Blueprint
# ------------------------------------------------------------

diagnostico_bp = Blueprint('diagnostico_bp', __name__)


# ------------------------------------------------------------
#  POST /api/diagnosticar
# ------------------------------------------------------------

@diagnostico_bp.route('/diagnosticar', methods=['POST'])
def diagnosticar():
    """
    Recibe una lista de síntomas y retorna el diagnóstico más probable.

    Request Body (JSON):
        {
            "sintomas": ["pantalla_azul", "se_apaga_solo", "reinicios_inesperados"]
        }

    Responses:
        200 - Diagnóstico encontrado
        400 - Entrada inválida o vacía
        500 - Error interno del motor Prolog
    """

    # -- Validar Content-Type ------------------------------------------------
    if not request.is_json:
        return jsonify({
            "error": "Content-Type debe ser application/json",
            "codigo": "CONTENT_TYPE_INVALIDO"
        }), 400

    body = request.get_json(silent=True)

    # -- Validar existencia del body -----------------------------------------
    if body is None:
        return jsonify({
            "error": "El cuerpo de la solicitud no es JSON válido",
            "codigo": "JSON_INVALIDO"
        }), 400

    # -- Validar campo 'sintomas' --------------------------------------------
    sintomas = body.get('sintomas')

    if sintomas is None:
        return jsonify({
            "error": "El campo 'sintomas' es requerido",
            "codigo": "CAMPO_REQUERIDO"
        }), 400

    if not isinstance(sintomas, list):
        return jsonify({
            "error": "El campo 'sintomas' debe ser una lista (array JSON)",
            "codigo": "TIPO_INVALIDO"
        }), 400

    if len(sintomas) == 0:
        return jsonify({
            "error": "La lista de síntomas no puede estar vacía",
            "codigo": "LISTA_VACIA"
        }), 400

    # -- Validar que cada síntoma sea un string no vacío --------------------
    for i, s in enumerate(sintomas):
        if not isinstance(s, str) or not s.strip():
            return jsonify({
                "error": f"El síntoma en la posición {i} no es un string válido",
                "codigo": "SINTOMA_INVALIDO",
                "posicion": i,
                "valor": s
            }), 400

    # -- Llamar al motor Prolog ----------------------------------------------
    try:
        resultado = obtener_diagnostico(sintomas)
    except Exception as e:
        return jsonify({
            "error": "Error interno al consultar el motor de inferencia",
            "codigo": "ERROR_MOTOR_PROLOG",
            "detalle": str(e)
        }), 500

    # -- Sin resultados ------------------------------------------------------
    if resultado is None:
        return jsonify({
            "error": "El motor de inferencia no retornó resultados",
            "codigo": "SIN_RESULTADO"
        }), 500

    # -- Respuesta exitosa ---------------------------------------------------
    return jsonify({
        "falla": resultado.get("falla"),
        "recomendacion": resultado.get("recomendacion"),
        "sintomas_evaluados": sintomas
    }), 200


# ------------------------------------------------------------
#  GET /api/sintomas
# ------------------------------------------------------------

@diagnostico_bp.route('/sintomas', methods=['GET'])
def listar_sintomas():
    """
    Retorna la lista completa de síntomas conocidos por el sistema experto.
    Útil para poblar selectores o checkboxes en el frontend.

    Response 200 (JSON):
        {
            "sintomas": ["pantalla_azul", "se_apaga_solo", ...],
            "total": 15
        }
    """

    try:
        sintomas = obtener_sintomas_conocidos()
    except Exception as e:
        return jsonify({
            "error": "Error al consultar los síntomas desde la base de conocimiento",
            "codigo": "ERROR_MOTOR_PROLOG",
            "detalle": str(e)
        }), 500

    if sintomas is None:
        return jsonify({
            "error": "No se pudieron obtener los síntomas",
            "codigo": "SIN_DATOS"
        }), 500

    return jsonify({
        "sintomas": sintomas,
        "total": len(sintomas)
    }), 200
