# AGENTS.md — Reglas del Monorepo TrackFlow

> Contrato de comportamiento para asistentes de IA que trabajan en este monorepo.
> Sigue siempre estas instrucciones al realizar cambios en el código.

---

## 1. Inicio de Sesión: Lectura Obligatoria

Antes de crear o editar cualquier archivo, lee **los tres** archivos de memory-bank indicados a continuación para reconstruir el contexto del proyecto:

1. **`memory-bank/projectbrief.md`** — Descripción del negocio, planteamiento del problema, objetivos por departamento y retos de IA.
2. **`memory-bank/techContext.md`** — Stack tecnológico, decisiones de arquitectura (9 documentadas), restricciones técnicas y convenciones.
3. **`memory-bank/progress.md`** — Estado actual, hitos completados, tareas pendientes y hoja de ruta.

A continuación, lee el AGENTS.md del subproyecto UI específico cuando trabajes dentro de `uis/<nombre-app>/`:

- **`uis/talent-pipeline-tracker/AGENTS.md`** — Reglas específicas de Next.js para agentes (cambios disruptivos, deprecaciones).

---

## 2. Flujo de Trabajo Pre-commit

Antes de confirmar cualquier cambio, ejecuta **los cuatro pasos siguientes en orden**:

### Paso 1 — Ejecutar el comprobador de tipos de TypeScript en los proyectos afectados
```bash
# Raíz del monorepo (compila src/ → dist/)
npx tsc --noEmit

# Cada proyecto UI con un tsconfig
cd uis/talent-pipeline-tracker && npx tsc --noEmit && cd ../..
```
Corrige todos los errores de tipos antes de continuar.

### Paso 2 — Ejecutar el formateador / linter en los archivos modificados
```bash
# Raíz: comprueba el formato de los archivos .ts / .json modificados (sin configuración aún — verificar manualmente)
# UI talent-pipeline-tracker:
cd uis/talent-pipeline-tracker && npx eslint . && cd ../..
```
Corrige todos los errores de lint. Si no existe configuración de linter para una carpeta, omitirla.

### Paso 3 — Actualizar `memory-bank/progress.md` si el comportamiento ha cambiado
- Si se ha añadido una nueva funcionalidad, se ha corregido un error o ha cambiado la firma/comportamiento de una función existente: actualiza la sección **"✅ Completado"**, añade las nuevas funciones a la tabla correspondiente y mueve elementos de **"⬜ Pendiente"** a **"✅ Completado"**.
- Si se ha creado, eliminado o renombrado un archivo: actualiza la sección **"Estructura del Monorepo"**.
- Actualiza la **fecha de última actualización** al principio del documento.
- **NO** modifiques `projectbrief.md` ni `techContext.md` a menos que cambien los objetivos del negocio o la intención arquitectónica.

### Paso 4 — Autorevisar el alcance del diff
- `git diff --stat` — confirma que solo han cambiado los archivos esperados (sin modificaciones accidentales).
- `git diff` — busca:
  - Secretos, tokens o credenciales hardcodeados (nunca los confirmes).
  - Código de depuración (`console.log`, `debugger`, `TODO` sin ticket asociado).
  - Artefactos generados confirmados por accidente (`dist/`, `node_modules/`, `.next/`).
  - `package-lock.json` u otros archivos de bloqueo modificados sin un cambio de dependencias correspondiente.
- Confirma que el cambio está alineado con algún objetivo de `memory-bank/projectbrief.md`.

---

## 3. Áreas Protegidas

Los siguientes archivos y directorios **NO deben modificarse** sin confirmación humana explícita:

| Ruta | Motivo |
|------|--------|
| `package-lock.json` | Archivo de bloqueo autogenerado. Solo actualizar cuando cambien las dependencias de `package.json`. |
| `node_modules/` | Nunca se confirma. Siempre en `.gitignore`. |
| `dist/` | Salida de compilación de `src/`. Regenerado con `npm run build`. No editar directamente. |
| `uis/talent-pipeline-tracker/node_modules/` | Nunca se confirma. Dependencias específicas de la UI. |
| `uis/talent-pipeline-tracker/.next/` | Caché de compilación de Next.js. No editar directamente. |
| `uis/talent-pipeline-tracker/AGENTS.md` | Contiene reglas de Next.js autogeneradas por `next dev`. No eliminar nunca el bloque `<!-- BEGIN/END:nextjs-agent-rules -->`. |
| `uis/talent-pipeline-tracker/next-env.d.ts` | Autogenerado por Next.js. No editar manualmente. |
| `uis/talent-pipeline-tracker/package-lock.json` | Archivo de bloqueo autogenerado para el proyecto UI. |
| `packages/shared/package.json` | Configuración del paquete de tipos compartidos. Los cambios de versión requieren aprobación humana. |
| `application.html` | No relacionado con TrackFlow Tech. Propietario desconocido. |
| `company-choice.md` | Documento de alcance del proyecto no relacionado. |
| `pagespeed-result.png` | Artefacto no relacionado. |
| `validation.js` | No relacionado con TrackFlow Tech. Propietario desconocido. |

### Áreas que requieren confirmación humana explícita para cambios significativos:

| Ruta | Condición |
|------|-----------|
| `uis/talent-pipeline-tracker/package.json` | Añadir o eliminar dependencias o cambiar scripts requiere aprobación. |
| `package.json` (raíz) | Añadir dependencias o cambiar scripts raíz requiere aprobación. |
| `tsconfig.json` (raíz o proyecto UI) | Cambiar opciones del compilador requiere aprobación. |
| `uis/talent-pipeline-tracker/eslint.config.mjs` | Cambiar reglas de lint requiere aprobación. |
| `src/types/models.ts` | Añadir/eliminar un modelo de dominio o cambiar la estructura de tipos (no solo añadir un campo) requiere aprobación. |
| `packages/shared/types/index.ts` | Cambiar los tipos base compartidos afecta a todos los proyectos. |
| `memory-bank/projectbrief.md` | Solo actualizar cuando cambien los objetivos del negocio (no después de cada tarea). |
| `memory-bank/techContext.md` | Solo actualizar cuando cambien las decisiones de arquitectura o las restricciones. |

---

## 4. Convenciones de Código (Referencia Rápida)

### Nomenclatura
- **Archivos:** camelCase para código (`search.ts`), kebab-case para configuración (`tsconfig.json`).
- **Interfaces/Tipos:** PascalCase (`Product`, `Shipment`).
- **Funciones:** camelCase con verbo + objeto (`findProductBySKU`, `selectBestCarrier`).
- **Variables:** camelCase, descriptivas (`sortedProducts`, `firstProduct`).

### Validaciones
Todas las funciones de validación devuelven `{ valid: boolean; errors: string[] }`.

### Puntuación de Transportistas (Scoring)
Puntuación 0–100: destino (20) + peso (20) + prioridad (15) + fragilidad (15) + onTimeRate × 0.3 (≤30). Apto si la puntuación ≥ 50.

### Patrones de archivos
- Añadir nuevas **funciones de utilidad** al módulo correcto en `src/utils/`.
- Añadir nuevos **modelos de dominio** a `src/types/models.ts`.
- Añadir nuevas **páginas UI** dentro de `uis/<app>/app/` siguiendo las convenciones de Next.js App Router.
- Añadir nuevos **agentes** dentro de `agents/<nombre-agente>/` con un README.
- Añadir nuevas **skills** dentro de `skills/<nombre-skill>/` con un SKILL.md.

---

## 5. Formato del Mensaje de Commit

```text
<tipo>(<ámbito>): <descripción breve>

<opcional: cuerpo con viñetas>
```

**Tipos:** `feat` | `fix` | `docs` | `refactor` | `test` | `chore`
**Ejemplos de ámbito:** `core` | `ui/talent-pipeline` | `agents` | `skills` | `memory-bank` | `infra`

---

*TrackFlow Tech — 4Geeks Academy · AI Engineering Track*
*Documento de reglas para agentes de IA.*