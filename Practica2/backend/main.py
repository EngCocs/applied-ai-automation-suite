from flask import Flask, jsonify
import os

app = Flask(__name__)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "ok",
        "message": "SmartBot API is running"
    }), 200

if __name__ == '__main__':
    # El host '0.0.0.0' es crucial para que sea accesible desde fuera del contenedor Docker
    app.run(host='0.0.0.0', port=8000, debug=True)