"""Pruebas unitarias y de integración completas para Calculator, Flags y Flask API."""

import pytest

from app import create_app
from feature_flags import FeatureFlagService
from main import Calculator, DivisionPorCeroError


def test_sums_2_numbers():
    """Verifica la operación de suma."""
    assert Calculator().sum(2, 2) == 4


def test_resta_2_numbers():
    """Verifica la operación de resta."""
    assert Calculator().resta(5, 3) == 2


def test_multiplicar_y_dividir():
    """Verifica multiplicación, división y protección contra división entre cero."""
    calc = Calculator()
    assert calc.multiplicar(4, 3) == 12
    assert calc.dividir(10, 2) == 5.0
    with pytest.raises(DivisionPorCeroError):
        calc.dividir(10, 0)
    assert len(calc.obtener_historial()) == 2


def test_health_endpoint():
    """Verifica que /health responda 200 OK para Render."""
    client = create_app(FeatureFlagService(sdk_key="")).test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_flags_apagados_retornan_404():
    """Con toggles en OFF, los endpoints protegidos responden 404 (fail-closed)."""
    flags = FeatureFlagService(
        sdk_key="",
        overrides={
            "resta_enabled": False,
            "multiplicacion_enabled": False,
            "division_enabled": False,
            "historial_enabled": False,
        },
    )
    client = create_app(flags).test_client()
    assert client.get("/api/resta?a=10&b=4").status_code == 404
    assert client.get("/api/multiplicar?a=3&b=4").status_code == 404
    assert client.get("/api/dividir?a=8&b=2").status_code == 404
    assert client.get("/api/historial").status_code == 404


def test_operaciones_completas_y_historial_con_flags_encendidos():
    """Con toggles al 100%, todas las operaciones e historial funcionan y validan errores."""
    flags = FeatureFlagService(sdk_key="")
    client = create_app(flags).test_client()

    assert client.get("/api/sumar?a=2&b=3").get_json()["resultado"] == 5
    assert client.get("/api/resta?a=10&b=4").get_json()["resultado"] == 6
    assert client.get("/api/multiplicar?a=3&b=4").get_json()["resultado"] == 12
    assert client.get("/api/dividir?a=9&b=3").get_json()["resultado"] == 3.0
    assert client.get("/api/dividir?a=9&b=0").status_code == 400

    hist_resp = client.get("/api/historial")
    assert hist_resp.status_code == 200
    assert len(hist_resp.get_json()["historial"]) == 4


def test_rollout_porcentual_deterministico():
    """Verifica el evaluador porcentual al 10% sobre 100 usuarios distintos."""
    flags = FeatureFlagService(sdk_key="", rollouts={"resta_enabled": 10})
    habilitados = sum(
        1 for i in range(100) if flags.is_enabled("resta_enabled", user_id=f"user-{i}")
    )
    assert 1 <= habilitados <= 25
