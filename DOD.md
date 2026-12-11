# ✅ Definition of Done (DoD) — Versión Final (Taller 3)

> **Estado:** Oficial a partir del Taller 3 · **Checklist de Fase 1:** ✅ Cerrada  
> **Repositorio:** [`Crixstian1425/Tests-and-Build-TBD`](https://github.com/Crixstian1425/Tests-and-Build-TBD)

---

## 1. DoD Técnico
- [x] **Código revisado:** Pull Request hacia `main` con revisión de pares (o pair/mob) y sin commits directos a `main`.
- [x] **CI verde (`test`):** `ruff check .` sin errores y suite completa de `pytest tests.py` pasando al 100%.
- [x] **Imagen Docker en GHCR:** Job `build_and_push` completado en `main` publicando `ghcr.io/crixstian1425/tests-and-build-tbd:latest`.
- [x] **Feature Toggle configurado (si aplica):** Flag registrado en `src/feature_flags.py` / ConfigCat con política *fail-closed* si no está listo para producción.
- [x] **Sin regresiones:** La funcionalidad existente (`sumar`, `resta`, `/health`) continúa pasando todas las pruebas.

## 2. DoD de Negocio
- [x] **Acceptance Criteria cumplidos:** Todos los criterios definidos en el Issue de GitHub verificados.
- [x] **Validable en destino:** La funcionalidad puede verificarse en la aplicación web (`/`, `/api/*`).
- [x] **PO conoce el estado del Toggle:** El Product Owner conoce si el flag inicia en `0%`, `10%` (interno) o `100%` (GA).

## 3. DoD de Despliegue (Render + Observabilidad)
- [x] **Auto-Deploy configurado:** Blueprint `render.yaml` apuntando a rama `main` con `autoDeploy: true`.
- [x] **Health Check pasando:** Endpoint `GET /health` responde `200 OK` (`{"status": "ok"}`).
- [x] **Logs y monitoreo básico:** Respuestas estructuradas en JSON y errores controlados (`400`, `404 feature_disabled`).
- [x] **Toggle en el estado acordado:** `CONFIGCAT_SDK_KEY` leída por variable de entorno (sin secretos hardcodeados en el código).

---

## 🛑 Política "Stop the Line"
Si el workflow `Test and Build` falla en `main` (`CI rojo`), **se detiene la creación de nuevas funcionalidades** y todo el equipo prioriza devolver `main` a verde antes de abrir nuevos PRs.
