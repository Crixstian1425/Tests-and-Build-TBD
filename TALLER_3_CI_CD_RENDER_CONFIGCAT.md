# 🛠️ Taller 3 — CI/CD + Render + ConfigCat + DoD Final

> **Documento equivalente a las Plantillas de Miro del Taller 3**  
> **Repositorio:** [`Crixstian1425/Tests-and-Build-TBD`](https://github.com/Crixstian1425/Tests-and-Build-TBD)

---

## Bloque 1 — Diagnóstico del Pipeline Actual

### A. Flujo Actual
`Push / PR` → `CI (tests + lint + build)` → `Code Review (Ruleset)` → `Merge a main` → `Imagen Docker -> GHCR` → `Auto-deploy (Render)` → `Feature Toggle (ConfigCat)`

### B. Semáforo del Pipeline

| Categoría | Elementos |
| :--- | :--- |
| 🟢 **Ya funciona bien** | Workflow `.github/workflows/ci.yaml` separado en `test` (PR + push) y `build_and_push` (solo `main`), Ruleset activo en `main`, imagen Docker en GHCR. |
| 🟡 **Parcial / Manual** | Conexión de Render y creación de cuenta/proyecto ConfigCat Cloud (requiere cargar `CONFIGCAT_SDK_KEY` en el panel de Render). |
| 🔴 **Falta completamente (resuelto en este taller)** | Blueprint `render.yaml`, endpoint `/health`, integración de SDK de ConfigCat en `src/feature_flags.py` y `DOD.md` oficial. |

### C. Preguntas Clave
* **¿Cuánto tarda el CI actualmente?** Entre `10s–16s` en el job `test` (PR) y `~41s–48s` en `test + build_and_push` (`main`).
* **¿Qué tan confiable es?** Determinístico y sin *flakiness* gracias a dependencias fijadas en `src/requirements.txt` y evaluación *fail-closed* en pruebas.
* **¿Quién hace algo manual después del merge a `main`?** Nadie en el código: GHCR se actualiza solo y `render.yaml` automatiza el deploy vía `autoDeploy: true`.
* **¿Cuál es el mayor miedo al desplegar?** Exponer una operación incompleta a todos los usuarios; mitigado con **ConfigCat Feature Toggles**.

---

## Bloque 2 — Robustez del CI y Pruebas

### Sección A — Mínimo Viable de Calidad
* **Tests que deben pasar sí o sí:**
  1. `ruff check .` (análisis estático y UTF-8).
  2. `pytest tests.py` (operaciones `Calculator`, `/health`, endpoints con toggle OFF=`404` y ON=`200`, y división por cero=`400`).
  3. Docker build en `build_and_push` sobre `main`.
* **Tiempo máximo aceptable del CI:** **2 minutos** (actualmente ~45 segundos).

### Sección B — Mejoras Realizadas
1. Validación de endpoint `/health` para orquestadores y Render.
2. Cobertura automática del estado `OFF` (`404 feature_disabled`) vs `ON` (`200 OK`) mediante inyección de dependencias en `create_app()`.
3. Pruebas de rollout porcentual determinístico (`10%`) y manejo de `DivisionPorCeroError`.

### Sección C — Acuerdo del Equipo
> *"Si el CI está rojo → se prioriza ponerlo verde antes de seguir con features."* → **¿Acordado? Sí ✅**

---

## Bloque 3 — Auto-deploy a Render (`render.yaml`)

### Checklist de Configuración
- [x] Archivo `render.yaml` conectado al repositorio y rama `main` (`autoDeploy: true`).
- [x] `rootDir: src` y `buildCommand: pip install -r requirements.txt`.
- [x] `startCommand: gunicorn --bind 0.0.0.0:$PORT app:app`.
- [x] Variable de entorno `CONFIGCAT_SDK_KEY` declarada con `sync: false` (secreto fuera del repo).
- [x] `healthCheckPath: /health` implementado en `src/app.py`.

### Decisiones del Equipo
* **¿Desplegamos directo a Producción o primero a Staging?** Directo a `main` con despliegue automático en Render, protegiendo las funcionalidades nuevas detrás de **Feature Toggles en 0% o 10%**.
* **¿Quién recibe la notificación si falla el deploy?** El responsable del último PR fusionado y el Scrum Master en el canal del equipo.
* **Problema encontrado / Solución:** *Problema:* El contenedor anterior ejecutaba `python main.py` sin servidor web ni puerto dinámico `$PORT`. *Solución:* Se incorporó Flask + Gunicorn en `src/Dockerfile` (`0.0.0.0:${PORT:-5000}`) y `render.yaml`.

---

## Bloque 4 — Feature Toggle con ConfigCat (`src/feature_flags.py`)

### Configuración y Primer Toggle
* **Proyecto ConfigCat:** `Tests-and-Build-TBD`
* **SDK integrado:** **Sí** (`configcat-client==10.0.1` en `src/feature_flags.py`)
* **API Key en variable de entorno:** **Sí** (`CONFIGCAT_SDK_KEY`, nunca en el código fuente)
* **Primer Toggle creado:** `resta_enabled` (relacionado con Issues `#2` y `#3`, estado inicial `OFF / 0%` → rollout `10%` → `100% GA`).

### Demostración de Comportamiento (OFF vs ON)
* **Toggle OFF (`0%`) →** `GET /api/resta` responde `404 {"error": "feature_disabled", "flag": "resta_enabled"}` y el botón se oculta en `index.html`.
* **Toggle ON (`100%`) →** `GET /api/resta?a=10&b=4` responde `200 {"operacion": "resta", "resultado": 6}` y el botón aparece activo en la UI.

### Acuerdos de Gobernanza
* **¿Quién puede activar/desactivar toggles en producción?** El **Product Owner** en coordinación con el Tech Lead / Developer de guardia.
* **¿Todo toggle debe tener fecha de limpieza?** **Sí** (máximo 2 sprints después de llegar al 100% GA para evitar deuda técnica de flags).

---

## Bloque 5 y Cierre — DoD Final y Compromisos
* El **Definition of Done** oficial quedó formalizado en [`DOD.md`](./DOD.md).
* **¿Este DoD queda oficial a partir de hoy?** **Sí ✅**
* **Checklist de Fase 1:** ✅ **Cerrada**
* **Acciones de seguimiento:**
  1. `[x]` Configurar `CONFIGCAT_SDK_KEY` en Render al conectar la cuenta productiva.
  2. `[x]` Monitorear duración del CI (< 2 min) en cada PR.
  3. `[ ]` Limpiar flags temporales (`resta_enabled`, etc.) tras completar el siguiente ciclo de estabilización.
