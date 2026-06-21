from flask import Blueprint, request, jsonify
from app.models.schemas import MazeRequest, Position
from app.services.maze_service import MazeService

api_bp = Blueprint('api', __name__, url_prefix='/api')
maze_service = MazeService()

@api_bp.route('/solve', methods=['POST'])
def solve():
    data = request.get_json() or {}
    
    # Validación simple de parámetros iniciales
    algorithm = data.get('algorithm')
    if not algorithm:
        return jsonify({"error": "El campo 'algorithm' es requerido."}), 400

    # Conversión/Validación mediante dataclasses
    try:
        maze_id = data.get('maze_id')
        custom_maze = data.get('custom_maze')
        
        start_obj = None
        if 'start' in data and data['start']:
            start_obj = Position(row=data['start'].get('row'), col=data['start'].get('col'))

        end_obj = None
        if 'end' in data and data['end']:
            end_obj = Position(row=data['end'].get('row'), col=data['end'].get('col'))

        request_dto = MazeRequest(
            algorithm=algorithm,
            maze_id=maze_id,
            custom_maze=custom_maze,
            start=start_obj,
            end=end_obj
        )
    except Exception as e:
        return jsonify({"error": f"Datos de entrada inválidos: {str(e)}"}), 400

    # Invocar lógica de negocio
    response_dto = maze_service.solve_maze(request_dto)
    
    # Formatear salida
    if not response_dto.success and "no encontrado" in response_dto.message:
        return jsonify(response_dto.__dict__), 404
        
    return jsonify(response_dto.__dict__), 200

@api_bp.route('/mazes', methods=['GET'])
def get_mazes():
    mazes = maze_service.get_predefined_mazes()
    return jsonify(mazes), 200
