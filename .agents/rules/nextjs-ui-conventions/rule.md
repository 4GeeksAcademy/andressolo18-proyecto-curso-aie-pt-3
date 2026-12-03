---
title: "Convenciones para Sub-proyectos UI (Next.js App Router)"
description: "Reglas específicas para trabajar dentro de uis/*, incluyendo estructura, scaffolding y restricciones de Next.js."
scope: "file:uis/**/*"
version: "1.0.0"
updated: "2026-12-02"
---

# Convenciones para Sub-proyectos UI (Next.js App Router)

## Propósito

Mantener consistencia arquitectónica en todos los sub-proyectos UI del
monorepo, evitando errores comunes de Next.js (cambios disruptivos entre
versiones, import path incorrectos, Server vs Client componentes) y
garantizando que las UIs sigan el patrón App Router de Next.js.

## Alcance

- **Condición de activación:** `file:uis/**/*` — el agente DEBE cargar esta
  regla cuando cree o modifique archivos dentro de cualquier subdirectorio
  `uis/<nombre-app>/`.
- **Archivos afectados:** todos los archivos bajo `uis/`.

## Aplicación

El agente DEBE aplicar estas reglas adicionales cuando el archivo que edita
se encuentra dentro de `uis/`.

## Reglas detalladas

### R2.1 — No modificar archivos autogenerados de Next.js

| Ruta | Motivo |
|------|--------|
| `uis/<app>/next-env.d.ts` | Autogenerado por Next.js. No editar manualmente. |
| `uis/<app>/.next/` | Caché de compilación. No editar directamente. |
| `uis/<app>/package-lock.json` | Bloqueo de dependencias. Actualizar solo via `npm install`. |

### R2.2 — Scaffolding de páginas

Toda nueva página dentro de `uis/<app>/app/` DEBE seguir el patrón de
Next.js App Router:

```
uis/<app>/app/<ruta>/
├── page.tsx          ← Componente de página (export default)
├── (sub-rutas)/      ← directorios anidados según la URL
└── (opcional)
    ├── layout.tsx    ← Layout compartido
    └── loading.tsx   ← Estado de carga (opcional)
```

### R2.3 — Convenciones de componentes

- Los componentes reutilizables residen en `uis/<app>/components/`
  agrupados por dominio (ej. `components/candidates/`).
- Los componentes DEBEN ser declarados con `"use client"` solo cuando
  usen hooks de cliente (useState, useEffect, etc.).
- Preferir Server Components por defecto (sin `"use client"`).

### R2.4 — Librería de API

Toda comunicación con el backend DEBE pasar por el módulo
`uis/<app>/lib/api.ts`. No se permite hacer fetch directamente desde
los componentes de página.

### R2.5 — Tipos compartidos

Cuando un tipo se necesita en más de un componente UI, DEBE definirse en
`uis/<app>/types/` y, si aplica a múltiples proyectos, promoverse a
`packages/shared/types/`.

### R2.6 — Ejecutar type-check y linter antes de commit

```bash
cd uis/<app> && npx tsc --noEmit && npx eslint . && cd ../..
```
El agente DEBE corregir cualquier error antes de finalizar la edición.

## Ejemplos de uso

```
❌ Se crea una nueva ruta como uis/talent-pipeline-tracker/app/candidates/
   new/page.tsx sin verificar que existe el AGENTS.md del sub-proyecto.
   → Riesgo: pasar por alto reglas específicas de ese proyecto.

✅ Se lee uis/talent-pipeline-tracker/AGENTS.md y luego se crea la página.
   → Seguro: se respetan las reglas del sub-proyecto.

❌ Se coloca un fetch a la API directamente en page.tsx.
   → Error: toda comunicación debe ir por lib/api.ts.

✅ Se crea la función en lib/api.ts y page.tsx la importa.
   → Correcto: la API está centralizada.
```