"""Pruebas unitarias para las operaciones de Calculator en src/main.py."""

from main import Calculator


def test_sums_2_numbers():
    """Verifica la operación base de suma (2 + 2 = 4)."""
    assert Calculator().sum(2, 2) == 4


def test_resta_2_numbers():
    """Verifica la operación de resta agregada en el Taller 2 (5 - 3 = 2)."""
    assert Calculator().resta(5, 3) == 2
