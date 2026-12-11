"""Aplicación web Flask para la Calculadora con Feature Toggles y Health Check.

Expone endpoints REST completos (suma, resta, multiplicación, división,
historial y health check) protegidos por Feature Flags compatibles con ConfigCat.
"""

import os
from typing import Optional

from flask import Flask, jsonify, request, send_from_directory

from feature_flags import FeatureFlagService
from main import Calculator, DivisionPorCeroError


def _parse_operands():
    """Extrae y valida los parámetros numéricos `a` y `b` de la query string."""
    a = float(request.args["a"])
    b = float(request.args["b"])
    # Conservar enteros limpios cuando no tienen parte decimal
    a_val = int(a) if a.is_integer() else a
    b_val = int(b) if b.is_integer() else b
    return a_val, b_val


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
            a, b = _parse_operands()
        except (KeyError, ValueError):
            return jsonify({"error": "Parámetros numéricos 'a' y 'b' requeridos"}), 400
        return jsonify({"operacion": "suma", "resultado": calc.sum(a, b)}), 200

    @app.get("/api/resta")
    def api_resta():
        """Endpoint de resta protegido detrás del toggle `resta_enabled`."""
        user_id = request.args.get("user_id", "anonymous")
        if not flags.is_enabled("resta_enabled", user_id=user_id):
            return jsonify({"error": "feature_disabled", "flag": "resta_enabled"}), 404
        try:
            a, b = _parse_operands()
        except (KeyError, ValueError):
            return jsonify({"error": "Parámetros numéricos 'a' y 'b' requeridos"}), 400
        return jsonify({"operacion": "resta", "resultado": calc.resta(a, b)}), 200

    @app.get("/api/multiplicar")
    def api_multiplicar():
        """Endpoint de multiplicación protegido detrás de `multiplicacion_enabled`."""
        user_id = request.args.get("user_id", "anonymous")
        if not flags.is_enabled("multiplicacion_enabled", user_id=user_id):
            return jsonify({"error": "feature_disabled", "flag": "multiplicacion_enabled"}), 404
        try:
            a, b = _parse_operands()
        except (KeyError, ValueError):
            return jsonify({"error": "Parámetros numéricos 'a' y 'b' requeridos"}), 400
        return jsonify({"operacion": "multiplicacion", "resultado": calc.multiplicar(a, b)}), 200

    @app.get("/api/dividir")
    def api_dividir():
        """Endpoint de división con validación de cero detrás de `division_enabled`."""
        user_id = request.args.get("user_id", "anonymous")
        if not flags.is_enabled("division_enabled", user_id=user_id):
            return jsonify({"error": "feature_disabled", "flag": "division_enabled"}), 404
        try:
            a, b = _parse_operands()
        except (KeyError, ValueError):
            return jsonify({"error": "Parámetros numéricos 'a' y 'b' requeridos"}), 400
        try:
            resultado = calc.dividir(a, b)
        except DivisionPorCeroError as exc:
            return jsonify({"error": str(exc)}), 400
        return jsonify({"operacion": "division", "resultado": resultado}), 200

    @app.get("/api/historial")
    def api_historial():
        """Endpoint del historial de operaciones detrás de `historial_enabled`."""
        user_id = request.args.get("user_id", "anonymous")
        if not flags.is_enabled("historial_enabled", user_id=user_id):
            return jsonify({"error": "feature_disabled", "flag": "historial_enabled"}), 404
        return jsonify({"historial": calc.obtener_historial()}), 200

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
