import os
from flask import Flask, jsonify
from flask_cors import CORS
from config import config_by_name

def create_app(config_name=None):
    """
    Application Factory para Doctor Byte.
    Inicializa Flask, configura CORS y prepara el registro de Blueprints.
    """
    app = Flask(__name__)
    
    # Determinar configuración basándose en la variable de entorno o argumento
    if not config_name:
        config_name = os.environ.get('FLASK_ENV', 'development')
        
    app.config.from_object(config_by_name.get(config_name, config_by_name['default']))
    
    # Configuración de CORS
    # Permite solicitudes desde cualquier origen para desarrollo; ajustar para producción.
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Ruta básica de verificación de estado
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({
            "status": "healthy",
            "message": "Doctor Byte API funcionando correctamente",
            "environment": config_name
        }), 200

    # TODO: Importar y Registrar Blueprints aquí
    # Ejemplos comentados para futura integración:
    # from controllers.diagnostic_controller import diagnostic_bp
    # app.register_blueprint(diagnostic_bp, url_prefix='/api/v1/diagnostic')

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=app.config.get('PORT', 5000))
