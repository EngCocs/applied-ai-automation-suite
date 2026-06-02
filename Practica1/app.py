

from flask import Flask, render_template
from flask_cors import CORS
from controllers.ruta_controller import ruta_bp


def create_app():
    """Factory function para crear y configurar la aplicación Flask."""

    app = Flask(__name__)


    CORS(app)

   
    app.register_blueprint(ruta_bp)

 
    @app.route("/", methods=["GET"])
    def index():
        return render_template("index.html")

    return app



if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
