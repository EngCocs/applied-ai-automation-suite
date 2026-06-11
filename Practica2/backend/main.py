import os
import threading
from flask_cors import CORS
from controllers.bot_controller import start_bot
from flask import Flask, jsonify, request
from config.db import get_db_connection
from controllers.admin_controller import admin_bp # Importamos el Blueprint
from controllers.auth_controller import auth_bp

app = Flask(__name__)
CORS(app)


# Registramos el Blueprint del CRUD
app.register_blueprint(admin_bp)
app.register_blueprint(auth_bp)

@app.route('/api/health', methods=['GET'])
def health_check():
    db_status = "disconnected"
    conn = get_db_connection()
    
    if conn is not None:
        try:
            cur = conn.cursor()
            cur.execute('SELECT 1')
            cur.close()
            conn.close()
            db_status = "connected"
        except Exception as e:
            db_status = f"error: {str(e)}"

    return jsonify({
        "status": "ok",
        "message": "SmartBot API is running",
        "database": db_status
    }), 200


if __name__ == '__main__':
    
    # Lanzamos el bot en un hilo secundario sin condicionales extraños
    bot_thread = threading.Thread(target=start_bot, daemon=True)
    bot_thread.start()

    # debug=False y use_reloader=False garantizan que solo exista UN proceso
    app.run(host='0.0.0.0', port=8000, debug=False, use_reloader=False)