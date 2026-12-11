"""Módulo principal del dominio de la Calculadora.

Implementa la clase Calculator con suma, resta, multiplicación, división
(con excepción de dominio DivisionPorCeroError) e historial de operaciones.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List


class DivisionPorCeroError(ValueError):
    """Excepción de dominio lanzada al intentar dividir entre cero."""


class Calculator:
    """Calculadora aritmética con historial en memoria e invariantes de dominio."""

    def __init__(self) -> None:
        """Inicializa el historial de operaciones vacío."""
        self.historial: List[Dict[str, Any]] = []

    def _registrar(self, operacion: str, a: float, b: float, resultado: float) -> float:
        """Registra una operación exitosa en el historial con marca de tiempo UTC."""
        self.historial.append(
            {
                "operacion": operacion,
                "a": a,
                "b": b,
                "resultado": resultado,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )
        return resultado

    def sum(self, a: int, b: int) -> int:
        """Retorna la suma de dos números (a + b) y registra en el historial."""
        res = a + b
        self._registrar("suma", a, b, res)
        return res

    def resta(self, a: int, b: int) -> int:
        """Retorna la resta de dos números (a - b) detrás de `resta_enabled`."""
        res = a - b
        self._registrar("resta", a, b, res)
        return res

    def multiplicar(self, a: float, b: float) -> float:
        """Retorna el producto (a * b) detrás de `multiplicacion_enabled`."""
        res = a * b
        self._registrar("multiplicacion", a, b, res)
        return res

    def dividir(self, a: float, b: float) -> float:
        """Retorna el cociente (a / b); lanza DivisionPorCeroError si b == 0."""
        if b == 0:
            raise DivisionPorCeroError("No es posible dividir entre cero.")
        res = a / b
        self._registrar("division", a, b, res)
        return res

    def obtener_historial(self) -> List[Dict[str, Any]]:
        """Retorna una copia del historial de operaciones ejecutadas."""
        return list(self.historial)
