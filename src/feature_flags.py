"""Módulo de gestión de Feature Toggles con soporte para ConfigCat Cloud.

Implementa el patrón de desacoplamiento entre Deploy y Release (Taller 2 y 3):
- Si existe la variable de entorno `CONFIGCAT_SDK_KEY`, consulta el SDK oficial
  de ConfigCat pasando un objeto `User` para soportar rollouts porcentuales.
- Si no hay clave configurada (por ejemplo en CI o pruebas locales), aplica una
  política fail-closed (apagado por defecto) o evalúa overrides explícitos y
  rollouts porcentuales determinísticos por `user_id`.
"""

import hashlib
import os
from typing import Dict, Optional

import configcatclient
from configcatclient.user import User

# Estado por defecto de los feature flags cuando no se usa ConfigCat Cloud.
# En Taller 2/3, los flags nuevos nacen apagados (0%) o en rollout controlado.
DEFAULT_ROLLOUTS: Dict[str, int] = {
    "resta_enabled": 10,  # Issue #3: rollout interno del 10% para validación
}


class FeatureFlagService:
    """Servicio centralizado para evaluar Feature Flags con ConfigCat o fallback."""

    def __init__(
        self,
        sdk_key: Optional[str] = None,
        rollouts: Optional[Dict[str, int]] = None,
        overrides: Optional[Dict[str, bool]] = None,
    ) -> None:
        """Inicializa el cliente de ConfigCat si hay SDK Key o usa modo local seguro."""
        self.sdk_key = sdk_key if sdk_key is not None else os.getenv("CONFIGCAT_SDK_KEY", "").strip()
        self.rollouts: Dict[str, int] = dict(DEFAULT_ROLLOUTS)
        if rollouts:
            self.rollouts.update(rollouts)
        self.overrides: Dict[str, bool] = dict(overrides) if overrides else {}
        self._client = configcatclient.get(self.sdk_key) if self.sdk_key else None

    def is_enabled(self, flag_key: str, user_id: str = "anonymous", default: bool = False) -> bool:
        """Evalúa si un feature flag está activo para un usuario específico.

        Orden de precedencia:
        1. Overrides inyectados en memoria (útil para pruebas unitarias determinísticas).
        2. Variable de entorno `FEATURE_FLAG_<NOMBRE>` (`true`/`false`/`1`/`0`).
        3. SDK oficial de ConfigCat si `CONFIGCAT_SDK_KEY` está configurada.
        4. Evaluador porcentual local determinístico (hash SHA-256 sobre `user_id`),
           con política fail-closed (`False`) si el flag no existe.
        """
        if flag_key in self.overrides:
            return self.overrides[flag_key]

        env_override = os.getenv(f"FEATURE_FLAG_{flag_key.upper()}")
        if env_override is not None:
            return env_override.strip().lower() in {"1", "true", "yes", "on"}

        if self._client is not None:
            user = User(identifier=user_id or "anonymous")
            return bool(self._client.get_value(flag_key, default, user))

        percentage = self.rollouts.get(flag_key, 0 if not default else 100)
        if percentage <= 0:
            return False
        if percentage >= 100:
            return True

        # Bucket determinístico 0..99 para simular rollout porcentual (ej. 10%)
        digest = hashlib.sha256(f"{flag_key}:{user_id}".encode("utf-8")).hexdigest()
        bucket = int(digest[:8], 16) % 100
        return bucket < percentage

    def get_all_flags(self, user_id: str = "anonymous") -> Dict[str, bool]:
        """Retorna un diccionario con el estado de todos los flags registrados."""
        keys = set(self.rollouts.keys()) | set(self.overrides.keys())
        return {key: self.is_enabled(key, user_id=user_id) for key in sorted(keys)}
