

from flask import Blueprint, request, jsonify
from services import prolog_service

# Blueprint para agrupar las rutas de este controlador ------------------
ruta_bp = Blueprint("ruta_controller", __name__)


@ruta_bp.route("/buscar_rutas", methods=["POST"])
def buscar_rutas():
    
    datos = request.get_json()

    #--------- Validacion de entrada ------------------------------------
    if not datos or "origen" not in datos or "destino" not in datos:
        return jsonify({
            "error": "Se requieren los campos 'origen' y 'destino' en el body JSON."
        }), 400

    origen = datos["origen"].strip().lower()
    destino = datos["destino"].strip().lower()

    if not origen or not destino:
        return jsonify({
            "error": "Los campos 'origen' y 'destino' no pueden estar vacíos."
        }), 400

    # ----- Llamada a la capa de servicio ----------------------------------------------
    try:
        ruta_corta = prolog_service.obtener_ruta_mas_corta(origen, destino)
        todas = prolog_service.obtener_todas_las_rutas(origen, destino)

        if ruta_corta is None:
            return jsonify({
                "error": f"No se encontró ninguna ruta entre '{origen}' y '{destino}'."
            }), 404

        return jsonify({
            "ruta_mas_corta": ruta_corta,
            "todas_las_rutas": todas
        }), 200

    except Exception as e:
        return jsonify({
            "error": f"Error interno al consultar Prolog: {str(e)}"
        }), 500


@ruta_bp.route("/agregar_conexion", methods=["POST"])
def agregar_conexion():
    
    datos = request.get_json()

    #--------- Validacion de entrada ------------------------------------
    campos_requeridos = ["origen", "destino", "distancia"]
    if not datos or not all(campo in datos for campo in campos_requeridos):
        return jsonify({
            "error": "Se requieren los campos 'origen', 'destino' y 'distancia'."
        }), 400

    origen = datos["origen"].strip().lower()
    destino = datos["destino"].strip().lower()

    try:
        kilometros = int(datos["distancia"])
    except (ValueError, TypeError):
        return jsonify({
            "error": "El campo 'distancia' debe ser un número entero."
        }), 400

    if kilometros <= 0:
        return jsonify({
            "error": "La distancia debe ser un número positivo."
        }), 400

    if not origen or not destino:
        return jsonify({
            "error": "Los campos 'origen' y 'destino' no pueden estar vacíos."
        }), 400

    # ----- Llamada a la capa de servicio ----------------------------------------------
    try:
        resultado = prolog_service.agregar_conexion(origen, destino, kilometros)
        return jsonify(resultado), 201

    except Exception as e:
        return jsonify({
            "error": f"Error interno al agregar conexión: {str(e)}"
        }), 500
