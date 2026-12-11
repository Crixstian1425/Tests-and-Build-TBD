"""Módulo principal del dominio de la Calculadora.

Contiene la clase Calculator desarrollada de forma incremental bajo
Trunk-Based Development (TBD) y Feature Toggles.
"""


class Calculator:
    """Calculadora aritmética con operaciones incrementales y seguras."""

    def sum(self, a: int, b: int) -> int:
        """Retorna la suma de dos números enteros (a + b)."""
        return a + b

    def resta(self, a: int, b: int) -> int:
        """Retorna la resta de dos números enteros (a - b).

        Implementada en el Taller 2 (Issue #2) como primer incremento
        protegido detrás del futuro feature flag `resta_enabled`.
        """
        return a - b
