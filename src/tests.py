"""Pruebas unitarias y de integración para Calculator, Feature Flags y API Flask."""

from feature_flags import FeatureFlagService
from main import Calculator
from app import create_app


def test_sums_2_numbers():
    """Verifica la operación base de suma (2 + 2 = 4)."""
    assert Calculator().sum(2, 2) == 4


def test_resta_2_numbers():
    """Verifica la operación de resta (5 - 3 = 2)."""
    assert Calculator().resta(5, 3) == 2


def test_health_endpoint():
    """Verifica que el endpoint /health responda 200 OK para Render."""
    client = create_app(FeatureFlagService(sdk_key="")).test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_resta_oculta_cuando_toggle_apagado():
    """Con `resta_enabled=False`, el endpoint /api/resta debe responder 404 (fail-closed)."""
    flags = FeatureFlagService(sdk_key="", overrides={"resta_enabled": False})
    client = create_app(flags).test_client()
    resp = client.get("/api/resta?a=10&b=4")
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "feature_disabled"


def test_resta_visible_cuando_toggle_encendido():
    """Con `resta_enabled=True`, el endpoint /api/resta retorna la diferencia correcta."""
    flags = FeatureFlagService(sdk_key="", overrides={"resta_enabled": True})
    client = create_app(flags).test_client()
    resp = client.get("/api/resta?a=10&b=4")
    assert resp.status_code == 200
    assert resp.get_json()["resultado"] == 6


def test_rollout_porcentual_deterministico():
    """Verifica que un rollout del 10% habilite aproximadamente al 10% de usuarios."""
    flags = FeatureFlagService(sdk_key="", rollouts={"resta_enabled": 10})
    habilitados = sum(
        1 for i in range(100) if flags.is_enabled("resta_enabled", user_id=f"user-{i}")
    )
    assert 1 <= habilitados <= 25
