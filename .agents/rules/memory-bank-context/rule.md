---
title: "Contexto Obligatorio del Proyecto (Memory Bank)"
description: "El agente DEBE leer los archivos de memoria del proyecto antes de cualquier edición."
scope: "always"
version: "1.0.0"
updated: "2026-12-02"
---

# Contexto Obligatorio del Proyecto

## Propósito

Garantizar que cualquier agente que opere sobre el repositorio reconstruya
el contexto completo del negocio, la arquitectura y el estado actual antes
de modificar archivos. Esto evita cambios inconsistentes con los objetivos
del proyecto o que rompan decisiones arquitectónicas previas.

## Alcance

- **Condición de activación:** `always` — el agente DEBE aplicar esta regla
  en TODAS las interacciones de edición sobre el repositorio.
- **Archivos afectados:** indirectamente todos, pues la regla condiciona el
  comportamiento del agente antes de tocar cualquier archivo.

## Aplicación

Antes de crear o modificar cualquier archivo en el repositorio, el agente
DEBE leer los siguientes archivos en este orden:

| Orden | Archivo | Propósito |
|-------|---------|-----------|
| 1 | `memory-bank/projectbrief.md` | Descripción del negocio, objetivos por departamento y retos de IA. |
| 2 | `memory-bank/techContext.md` | Stack tecnológico, decisiones de arquitectura, restricciones y convenciones. |
| 3 | `memory-bank/progress.md` | Estado actual, hitos completados, tareas pendientes y hoja de ruta. |
| 4 | `AGENTS.md` | Contrato de comportamiento del monorepo (pre-commit, áreas protegidas, convenciones). |

> **Importante:** Los archivos `projectbrief.md` y `techContext.md` NO deben
> modificarse a menos que cambien los objetivos del negocio o las decisiones
> arquitectónicas. Solo `progress.md` se actualiza tras cada cambio funcional.

### Sub-proyectos UI

Cuando se trabaje dentro de `uis/<nombre-app>/`, el agente DEBE leer además
el archivo `uis/<nombre-app>/AGENTS.md` (si existe) para conocer las reglas
específicas de ese sub-proyecto.

## Reglas detalladas

### R1.1 — Lectura pre-edición obligatoria
Antes del primer `edit` o `create` de la sesión, el agente DEBE haber leído
los 4 archivos de la tabla. Si el agente ya los leyó en un turno anterior
de la misma sesión, puede saltarse este paso (pero DEBE verificar que no
hayan cambiado desde entonces).

### R1.2 — Conservación de archivos fuente
`projectbrief.md` y `techContext.md` son documentos fuente del negocio y la
arquitectura. El agente NO DEBE modificarlos a menos que el usuario instruya
explícitamente un cambio en los objetivos del negocio o en las decisiones
arquitectónicas.

### R1.3 — Actualización de progreso
Después de cualquier cambio funcional (nueva funcionalidad, corrección de
error, cambio de firma/comportamiento), el agente DEBE actualizar
`memory-bank/progress.md` reflejando el nuevo estado, moviendo elementos de
"Pendiente" a "Completado" y añadiendo nuevas entradas cuando corresponda.

### R1.4 — Fecha de última actualización
Tras modificar `progress.md`, el agente DEBE actualizar la fecha de última
actualización al principio del documento.

## Ejemplos de uso

```
❌ El agente edita src/utils/collections.ts sin leer el memory-bank.
   → Riesgo: viola una convención de nomenclatura o una restricción técnica.

✅ El agente lee los 4 archivos del memory-bank, luego edita el archivo.
   → Seguro: conoce el contexto y las reglas del proyecto.

❌ El agente modifica techContext.md para añadir una dependencia.
   → Error: las decisiones de arquitectura requieren confirmación humana.

✅ El agente añade una función a src/utils/collections.ts y actualiza
   progress.md reflejando la nueva utilidad disponible.
   → Correcto: cambia el código y mantiene la memoria al día.
```