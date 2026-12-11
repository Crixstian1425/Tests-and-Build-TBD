# 📘 Scrum + TBD Playbook — Taller 1

> **Taller 1:** Adaptación de Scrum a entornos de Despliegue Continuo (CD) y Trunk-Based Development (TBD)  
> **Repositorio:** [`Crixstian1425/Tests-and-Build-TBD`](https://github.com/Crixstian1425/Tests-and-Build-TBD)

---

## 1. Diagnóstico del Flujo Actual (Miro / Pizarra Digital)

El equipo analizó el flujo de trabajo inicial encontrado en el repositorio base (`Commit -> PR -> CI -> Code Review -> Merge a main -> Imagen Docker -> ¿Deploy?`):

```mermaid
flowchart LR
    A["🟢 Commit<br/>(Rama corta)"] --> B["🟡 PR<br/>(Sin Ruleset aún)"]
    B --> C["🟡 CI Monolítico<br/>(test_and_build junto)"]
    C --> D["🟡 Code Review<br/>(Sin regla 1 aprobación)"]
    D --> E["🟢 Merge a main"]
    E --> F["🟢 Imagen Docker<br/>(Push a GHCR)"]
    F --> G["🔴 ¿Deploy?<br/>(Manual / sin Render ni Toggles)"]
```

### Semáforo de Fricciones Detectadas

| Estado | Elemento del Flujo | Hallazgo |
| :---: | :--- | :--- |
| 🟢 **Funciona bien** | Linter y pruebas unitarias | `ruff` y `pytest` están configurados en `src/requirements.txt` y ejecutándose automáticamente. |
| 🟢 **Funciona bien** | Empaquetado Docker | Existe `src/Dockerfile` ligero (`python:3.11-slim`) con publicación en GHCR. |
| 🟡 **Genera fricción** | Workflow monolítico (`test_and_build.yaml`) | Un solo job mezcla pruebas (`test`) con construcción/subida de imagen (`build_and_push`) sin separar PRs de pushes a `main`. |
| 🟡 **Genera fricción** | Protección de rama `main` | No existe Ruleset ni Branch Protection obligando PR, 1 aprobación y checks verdes antes del merge. |
| 🔴 **Rompe el flujo / miedo** | Ausencia de Feature Toggles y Auto-Deploy | No hay forma de integrar código incompleto de forma segura (rollout 0% -> 10% -> 100%) ni despliegue continuo automático con health check. |

### Respuestas a las Preguntas Rápidas del Diagnóstico

1. **¿Cuánto tiempo vive normalmente una rama?**  
   Meta TBD: **≤ 1 día** (ramas cortas como `feature/resta-calculator` que se integran rápido a `main`).
2. **¿Qué tan seguido integramos realmente a `main`?**  
   Al menos **1 vez al día** por cada incremento vertical pequeño.
3. **¿Nuestro DoD actual incluye "está en `main` y es desplegable"?**  
   No estaba formalizado al inicio; este Playbook y los talleres siguientes establecen esa regla como obligatoria.

---

## 2. Roles Adaptados a TBD + Continuous Deployment

| Rol | Responsabilidad Clave en TBD + CD | Compromiso Concreto ("A partir de mañana...") |
| :--- | :--- | :--- |
| **Product Owner (PO)** | Prioriza por valor + riesgo de despliegue + tamaño del batch. Decide cuándo activar/apagar **Feature Toggles**. Participa en el sliceado vertical. | *"Voy a partir cada historia en incrementos pequeños (≤ 1 día) con Feature Toggle definido antes de entrar al Sprint."* |
| **Developers** | Responsabilidad colectiva de mantener `main` siempre verde y desplegable. Cambios pequeños y ownership total del pipeline. | *"Voy a correr `ruff` y `pytest` localmente, trabajar en ramas de menos de 24h y proteger el código nuevo detrás de un toggle cuando no esté listo para producción."* |
| **Scrum Master (SM)** | Facilita la disciplina de integración diaria. Elimina el miedo a romper `main`. Protege tiempo para mejorar el pipeline CI/CD. | *"Voy a hacer visible el estado del pipeline en cada Daily y priorizar arreglar un CI rojo antes que abrir nuevos features."* |

---

## 3. Artefactos y Ceremonias Adaptadas + "Traduce tu realidad"

### 3.1 Tabla de Adaptación Scrum → TBD + CD

| Artefacto / Ceremonia | Versión Clásica | Adaptación TBD + CD |
| :--- | :--- | :--- |
| **Product Backlog** | Lista priorizada de historias | Historias sliceadas verticalmente + plan de Feature Toggle + Acceptance Criteria validables en producción. |
| **Sprint Backlog** | Trabajo comprometido para todo el sprint | Incrementos pequeños que se planean integrar a `main` idealmente a diario. |
| **Incremento** | Entregable consolidado al final del sprint | Cualquier commit en `main` que pase el CI (`test` + `build_and_push`) ya es un Incremento potencialmente desplegable. |
| **Daily Scrum** | Qué hice / qué haré / impedimentos | Qué voy a integrar **hoy** a `main` y qué necesito (review, toggle, pruebas) para que sea seguro. |
| **Sprint Review** | Demo del incremento al final del sprint | Demo en vivo de lo que ya está (o puede estar detrás de toggle) en producción + feedback real. |
| **Sprint Retrospective** | Mejorar el proceso general del equipo | Mejorar flujo de valor + salud/velocidad del pipeline CI/CD + disciplina de TBD. |

### 3.2 Actividad "Traduce tu realidad" — Historias Sliceadas para TBD

Se re-escribieron las historias del backlog de la Calculadora para poder integrarlas en incrementos diarios con Feature Toggles:

1. **Historia #1 — Backend protegido por Toggle (Rollout 0%)**  
   * *Título:* `feat: agregar método resta() a Calculator con toggle de feature desactivado`  
   * *Criterio de aceptación:* Método `resta()` implementado y cubierto en `tests.py`, CI en verde y flag `resta_enabled` apagado por defecto (0%).
2. **Historia #2 — Exposición controlada en UI (Rollout 10%)**  
   * *Título:* `feat: exponer resta() en el frontend detrás del toggle (rollout interno)`  
   * *Criterio de aceptación:* UI (`index.html`/`script.js`) conectada al endpoint de resta, visible únicamente si el flag está activo (10% rollout interno).
3. **Historia #3 — Operaciones completas y liberación (Rollout 100%)**  
   * *Título:* `feat: multiplicación, división e historial + encender toggle al 100%`  
   * *Criterio de aceptación:* Todas las operaciones e historial funcionando, flags al 100% y DoD completo verificado.

**Acuerdos sobre Review y Retro:**
* En la **Sprint Review**, la demo se realiza sobre el entorno desplegado (Render / app web), mostrando el comportamiento con el toggle en `OFF` (fail-closed) y en `ON`.
* En la **Sprint Retrospective**, se revisa la duración del CI, la cantidad de PRs bloqueados/revertidos y el porcentaje de ramas con vida menor a 1 día.

---

## 4. Núcleo del Playbook (Acuerdos Vivos del Equipo)

### 4.1 Principios Acordados (Máximo 5)
1. **`main` siempre verde y desplegable:** Ningún commit roto permanece en la rama principal.
2. **Batch pequeño e integración diaria:** Preferimos 4 PRs pequeños al día que 1 PR gigante al final de la semana.
3. **Desacoplar Despliegue (Deploy) de Liberación (Release):** El código viaja a `main` y se despliega detrás de Feature Toggles.
4. **Calidad automatizada como compuerta:** Linter (`ruff`), pruebas (`pytest`) y Docker build validan cada cambio.
5. **Stop the Line:** Si el pipeline de `main` se pone rojo, todo el equipo prioriza devolverlo a verde antes de seguir con nuevas funcionalidades.

### 4.2 Reglas de Oro de Integración a `main`
1. Prohibido hacer `push` directo a `main` (siempre mediante Pull Request con rama de vida corta).
2. Todo PR requiere al menos **1 aprobación** y que el check **`test`** pase en verde.
3. Las ramas deben estar actualizadas respecto a `main` antes de hacer merge.
4. Todo PR merged se elimina inmediatamente (`git branch -D` / `--delete`) para evitar ramas zombis.
5. Toda funcionalidad incompleta debe quedar protegida detrás de un Feature Toggle apagado (`OFF` / 0%).

### 4.3 Definition of Done (DoD) Preliminar
* **Técnico:** Código limpio y comentado, `ruff check` sin errores, pruebas en `pytest` pasando, PR revisado e imagen Docker compilada en `main`.
* **Negocio:** Criterios de aceptación verificables en el entorno desplegado y estado del Feature Toggle acordado con el PO.

### 4.4 Decisiones Pendientes (a resolver en Laboratorio TBD, Taller 2, Taller 3 y Taller 4)
* Separar `.github/workflows/test_and_build.yaml` en `.github/workflows/ci.yaml` con jobs `test` y `build_and_push` y activar Branch Ruleset en `main` (**Lab TBD**).
* Crear los 3 Issues en GitHub, vincularlos al tablero del proyecto y entregar `resta()` por PR (**Taller 2**).
* Configurar Auto-Deploy a Render (`render.yaml` + `/health`), SDK de **ConfigCat** por variable de entorno y **DoD Final** (**Taller 3**).
* Formalizar el **Definition of Ready (DoR)** y el plan de integración diaria (**Taller 4**).
