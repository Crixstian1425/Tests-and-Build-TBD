"""Aplicación web Flask para la Calculadora con Feature Toggles y Health Check.

Expone endpoints REST para operar la calculadora, consultar el estado de
feature flags en ConfigCat y verificar la salud del servicio en Render (/health).
"""

import os
from typing import Optional

from flask import Flask, jsonify, request, send_from_directory

from feature_flags import FeatureFlagService
from main import Calculator


def create_app(flag_service: Optional[FeatureFlagService] = None) -> Flask:
    """Fábrica de la aplicación Flask con inyección de dependencias para testing."""
    app = Flask(__name__, static_folder="static", static_url_path="")
    calc = Calculator()
    flags = flag_service or FeatureFlagService()

    @app.get("/")
    def index():
        """Sirve la interfaz web principal de la calculadora."""
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/health")
    def health():
        """Endpoint de Health Check requerido por Render y orquestadores."""
        return jsonify({"status": "ok", "service": "calculadora-tbd"}), 200

    @app.get("/api/flags")
    def api_flags():
        """Retorna los feature flags evaluados para el `user_id` recibido."""
        user_id = request.args.get("user_id", "anonymous")
        return jsonify({"user_id": user_id, "flags": flags.get_all_flags(user_id)}), 200

    @app.get("/api/sumar")
    def api_sumar():
        """Endpoint base de suma (siempre habilitado)."""
        try:
            a = int(request.args["a"])
            b = int(request.args["b"])
        except (KeyError, ValueError):
            return jsonify({"error": "Parámetros 'a' y 'b' enteros requeridos"}), 400
        return jsonify({"operacion": "suma", "resultado": calc.sum(a, b)}), 200

    @app.get("/api/resta")
    def api_resta():
        """Endpoint de resta protegido detrás del toggle `resta_enabled`."""
        user_id = request.args.get("user_id", "anonymous")
        if not flags.is_enabled("resta_enabled", user_id=user_id):
            return jsonify({"error": "feature_disabled", "flag": "resta_enabled"}), 404
        try:
            a = int(request.args["a"])
            b = int(request.args["b"])
        except (KeyError, ValueError):
            return jsonify({"error": "Parámetros 'a' y 'b' enteros requeridos"}), 400
        return jsonify({"operacion": "resta", "resultado": calc.resta(a, b)}), 200

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
