from flask import Flask, jsonify
from config.db import get_db_connection
from controllers.admin_controller import admin_bp # Importamos el Blueprint
from controllers.auth_controller import auth_bp

app = Flask(__name__)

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
    app.run(host='0.0.0.0', port=8000, debug=True)