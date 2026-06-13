import os
from flask import Flask, jsonify
from flask_cors import CORS
from config import config_by_name
from services.telegram_service import iniciar_bot_en_background

def create_app(config_name=None):

    app = Flask(__name__)

    #  Configuración 
    if not config_name:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app.config.from_object(config_by_name.get(config_name, config_by_name['default']))

    # -- CORS 
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # -- Health check 
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({
            "status": "healthy",
            "message": "Doctor Byte API funcionando correctamente",
            "environment": config_name
        }), 200

    #  Blueprints 
    from controllers.diagnostico_controller import diagnostico_bp
    from controllers.historial_controller import historial_bp
    from controllers.kb_controller import kb_bp
    from controllers.config_controller import config_bp
    app.register_blueprint(diagnostico_bp, url_prefix='/api')
    app.register_blueprint(historial_bp, url_prefix='/api')
    app.register_blueprint(kb_bp, url_prefix='/api/kb')
    app.register_blueprint(config_bp, url_prefix='/api')

    return app


if __name__ == "__main__":
    app = create_app()
    
    #  bot de Telegram en segundo plano
    iniciar_bot_en_background()
    
    #  evitar que el bot se ejecute dos veces en modo debug
    app.run(debug=True, host="0.0.0.0", port=5000, use_reloader=False)
