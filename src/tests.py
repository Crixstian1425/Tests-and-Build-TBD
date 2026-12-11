"""Pruebas unitarias iniciales para el módulo main.py."""

from main import Calculator


def test_sums_2_numbers():
    """Verifica que la suma básica de dos enteros funcione correctamente."""
    assert Calculator().sum(2, 2) == 4
