# Tech Context — TrackFlow

> Documento técnico que describe el stack tecnológico, las decisiones de arquitectura tomadas y las restricciones técnicas del proyecto TrackFlow Tech.

---

## 🧱 Stack Tecnológico

### Lenguajes y runtime

| Tecnología | Versión | Uso |
|-----------|---------|-----|
| **TypeScript** | ^7.0.2 | Lenguaje principal del monorepo. Tipado estricto en toda la base de código. |
| **Node.js** | — | Runtime para herramientas de build y scripts del lado servidor. |
| **Python** | — | Lenguaje secundario para agentes de IA (skills data-analysis, agent templates). |

### Frontend

| Tecnología | Versión | Uso |
|-----------|---------|-----|
| **Next.js** | 16.4.6 | Framework React para aplicaciones frontend del monorepo (UIs). |
| **React** | 19.3.0 | Librería de UI. |
| **Tailwind CSS** | 4.3.3 | Framework de estilos utility-first, integrado con Turbopack. |
| **Turbopack** | — | Bundler nativo de Next.js, con regla para procesar CSS vía `@tailwindcss/turbopack`. |

### Configuración de TypeScript

#### Raíz del monorepo (`tsconfig.json`)

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "module": "ES2020",
    "moduleResolution": "bundler",
    "lib": ["ES2020", "DOM"],
    "outDir": "dist",
    "rootDir": "src",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "declaration": true
  },
  "include": ["src/**/*.ts"]
}
```

- **Target ES2020** y **module ES2020** con resolución `bundler` para compatibilidad con empaquetadores modernos.
- **strict: true** para tipado estricto en toda la base.
- **declaration: true** para generar archivos `.d.ts` en el directorio de salida.

#### UI: talent-pipeline-tracker (`tsconfig.json`)

- Target ES2017 (compatibilidad con navegadores).
- Module ESNext con resolución `bundler`.
- Path alias `@/*` mapeado a la raíz del proyecto UI.
- JSX con `react-jsx` (React 19).
- Plugin `next` para integración con Next.js.

### Repositorio y dependencias

#### Raíz (`package.json`)

```json
{
  "type": "commonjs",
  "dependencies": {
    "typescript": "^7.0.2"
  }
}
```

- **Monorepo sin workspace manager** (por ahora). Las dependencias se gestionan por subproyecto.
- `npm run build` ejecuta `tsc` para compilar `src/` → `dist/`.
- `npm run dev` / `npm run start` sirven archivos estáticos con `http-server` en el puerto 3000.

#### Paquete compartido (`packages/shared/package.json`)

```json
{
  "name": "@repo/shared-types",
  "version": "0.0.1",
  "private": true,
  "main": "index.ts",
  "types": "index.ts"
}
```

- Paquete privado con tipos compartidos para proyectos transversales.
- Exporta tipos base: `Id` (string) y `BaseEntity { id, createdAt?, updatedAt? }`.
- Sirve como placeholder extensible para tipos de dominio (Location, Sale, Customer, etc.).

#### UI: talent-pipeline-tracker

```json
{
  "dependencies": {
    "next": "16.4.6",
    "react": "19.3.0",
    "react-dom": "19.3.0"
  },
  "devDependencies": {
    "@tailwindcss/turbopack": "4.3.3",
    "tailwindcss": "4.3.3",
    "typescript": "^5",
    "eslint": "^9",
    "eslint-config-next": "16.4.6"
  }
}
```

---

## 🏗️ Estructura del Monorepo

```
/
├── agents/                    # Agentes de IA (asistentes, copilotos internos)
│   ├── _template/             #   Template para crear nuevos agentes
│   │   ├── agent.py
│   │   └── tests/
│   └── tools/                 #   Herramientas compartidas para agentes
├── data/                      # Datos del proyecto
│   ├── eval/                  #   Evaluaciones
│   ├── pipelines/             #   Pipelines de datos
│   ├── process/               #   Datos procesados
│   └── raw/                   #   Datos en bruto
├── docs/                      # Documentación general
├── infra/                     # Infraestructura y configuraciones de despliegue
├── internal/                  # Documentación interna de TrackFlow Tech
├── mcps/                      # Servidores MCP (Model Context Protocol)
├── memory-bank/               # Memoria persistente del proyecto
│   └── projectbrief.md
├── packages/                  # Paquetes compartidos
│   └── shared/
│       ├── package.json
│       └── types/
│           └── index.ts       # Tipos base (Id, BaseEntity)
├── scripts/                   # Scripts de utilidad
├── services/                  # Servicios backend (APIs, workers)
├── shared/                    # Código compartido adicional
├── skills/                    # Skills reutilizables para agentes
│   ├── _template/             #   Template SKILL.md
│   ├── code-review/           #   Skill de revisión de código
│   ├── data-analysis/         #   Skill de análisis de datos
│   │   ├── resources/
│   │   └── scripts/
│   │       └── pandas_clean.py
│   └── research/              #   Skill de investigación
│       ├── examples/
│       └── templates/
├── src/                       # Código fuente principal (TrackFlow core)
│   ├── index.ts               #   Punto de entrada con ejemplos de uso
│   ├── index.html             #   Página de pruebas HTML
│   ├── data/
│   │   └── mockData.ts        #   Datos mock de ejemplo
│   ├── types/
│   │   └── models.ts          #   Modelos de dominio (Product, Shipment, Carrier, InventoryMovement)
│   └── utils/
│       ├── search.ts          #   Algoritmos de búsqueda
│       ├── collections.ts     #   Filtros y ordenaciones
│       ├── transformations.ts #   Cálculos, scoring y agregaciones
│       └── validations.ts     #   Validaciones de negocio
├── uis/                       # Aplicaciones frontend
│   └── talent-pipeline-tracker/  # UI de seguimiento de candidatos
│       ├── app/               #   App Router de Next.js
│       ├── components/        #   Componentes React
│       ├── lib/               #   Utilidades (api.ts)
│       └── types/             #   Tipos del dominio (Candidate)
├── workflows/                 # Workflows y automatizaciones
├── CONTEXT.md                 # Contexto general del proyecto
├── trackflow-BRIEFING.md      # Briefing original de TrackFlow
└── package.json               # Config raíz del monorepo
```

---

## 🧩 Decisiones de Arquitectura

### 1. Monorepo unificado

Se ha optado por un **monorepo sin workspace manager explícito** (por ahora) que centraliza todo el código del proyecto: backend, frontend, agentes, skills, datos e infraestructura. Esto facilita:

- Compartición de tipos entre proyectos (`@repo/shared-types`).
- Visibilidad completa de la arquitectura.
- Coordinación entre los distintos equipos y áreas.

### 2. Separación por dominios físicos (`src/`)

El código fuente principal (`src/`) está organizado en torno a los **tres actores fundamentales de la logística** de TrackFlow:

| Actor | Modelo | Funcionalidades asociadas |
|-------|--------|--------------------------|
| **Producto** (`Product`) | SKU, categoría, peso, dimensiones, almacén, stock, costo, fragilidad | Búsqueda, filtros por almacén/categoría, alertas de stock bajo |
| **Envío** (`Shipment`) | ID, SKU, origen, destino, prioridad, transportista, estado | Búsqueda, agrupación por estado, cálculo de costes |
| **Transportista** (`Carrier`) | ID, nombre, países, tarifas, métricas de rendimiento, restricciones | Scoring, selección inteligente, ranking por confiabilidad |

### 3. Utilidades modulares por operación (`src/utils/`)

Las operaciones sobre los modelos se organizan en cuatro módulos con responsabilidades claras:

- **`search.ts`** — Búsqueda lineal por SKU/ID y búsqueda binaria por peso.
- **`collections.ts`** — Filtros (por almacén, categoría, stock bajo) y ordenaciones (por stock, por tasa de puntualidad).
- **`transformations.ts`** — Motor de scoring de transportistas, selección del mejor transportista, cálculo de costes, agregaciones y reportes.
- **`validations.ts`** — Validaciones de negocio para Producto, Envío y Transportista.

### 4. Motor de selección inteligente de transportista

El sistema de scoring (`scoreCarrierForShipment`) evalúa transportistas con una puntuación de 0–100 basada en:

| Factor | Peso |
|--------|------|
| Opera en el país de destino | 20 pts |
| Capacidad de peso suficiente | 20 pts |
| Soporta la prioridad solicitada | 15 pts |
| Maneja productos frágiles (si aplica) | 15 pts |
| Tasa de entrega a tiempo × 0.3 | hasta 30 pts |

Se considera un transportista apto si su puntuación ≥ 50, seleccionando el de menor costo entre los aptos.

### 5. Aplicaciones frontend autocontenidas (`uis/`)

Cada UI es un proyecto Next.js independiente dentro de `uis/`, con su propio `package.json`, `tsconfig.json` y configuración ESLint. La primera UI implementada es **talent-pipeline-tracker**, un gestor de candidatos con:

- App Router de Next.js 16 con layouts y loading states.
- Componentes para listado, formulario e interacciones de candidatos.
- API service layer con tipado estricto.
- Tailwind CSS 4 con Turbopack.

### 6. Agentes y Skills reutilizables

- **`agents/`** — Centraliza agentes de IA (asistentes, copilotos internos). Incluye un template Python para crear nuevos agentes con estructura de tests.
- **`skills/`** — Skills reutilizables que estandarizan cómo los agentes asisten al equipo: code-review, data-analysis (con script pandas_clean.py), research. Cada skill incluye documentación de uso, ejemplos y recursos.
- **`mcps/`** — Servidores MCP para exponer herramientas y recursos a los modelos de IA.

### 7. Datos separados por estado de procesamiento (`data/`)

La carpeta `data/` organiza los datasets según su madurez:

- **raw/** — Datos en bruto tal como llegan.
- **process/** — Datos procesados y transformados.
- **pipelines/** — Pipelines de procesamiento.
- **eval/** — Datos de evaluación.

### 8. Servicios backend desacoplados (`services/`)

Cada subcarpeta en `services/` corresponde a un servicio backend específico (API o worker), con su propia documentación técnica y funcional.

### 9. Workflows y automatizaciones (`workflows/`)

Centraliza las automatizaciones operativas: integraciones, tareas programadas, orquestación de procesos, notificaciones y sincronizaciones entre sistemas.

---

## 🚫 Restricciones Técnicas

### Restricciones de lenguaje y runtime

- **TypeScript** es el lenguaje principal; **Python** se usa solo para scripts de IA y agentes.
- El módulo principal del monorepo es CommonJS (`"type": "commonjs"` en `package.json` raíz).
- La UI `talent-pipeline-tracker` usa TypeScript 5.x (no la version 7 de la raíz).

### Restricciones de compilación

- **Raíz:** `tsc` compila `src/` → `dist/`. Target ES2020 con módulos ES2020.
- **UI Next.js:** No se compila con `tsc` sino con Turbopack (bundler nativo de Next.js 16).
- Los archivos HTML estáticos (`src/index.html`, `index.html`, `application.html`) se sirven directamente con `http-server` sin compilación.

### Restricciones de frontend

- Todas las UIs usan **Next.js App Router** (carpeta `app/`) con layouts, loading y not-found states.
- Las rutas dinámicas siguen el patrón `[param]/` de Next.js.
- Tailwind CSS 4 se integra vía Turbopack (no PostCSS standalone).
- ESLint 9 con configuración plana (`eslint.config.mjs`) basada en `eslint-config-next`.

### Restricciones de infraestructura

- No hay infraestructura cloud desplegada todavía; el proyecto está en fase de desarrollo local.
- No hay CI/CD configurado en el monorepo.
- Dos almacenes físicos, dos sistemas WMS distintos, un ERP heredado — el código debe abstraer estas diferencias.

### Restricciones de datos

- Los datos mock (`src/data/mockData.ts`) son de ejemplo y no reflejan datos reales de TrackFlow.
- No hay base de datos ni sistema de persistencia implementado aún.
- Tipos de datos con fechas usan el tipo `Date` de JavaScript nativo.

### Restricciones operativas

- **Dos países, dos idiomas** (español e inglés) — agentes y skills deben soportar ambos idiomas, empezando por uno base.
- **Disponibilidad 24/7** — los sistemas críticos (portal de seguimiento, agente de CX, dashboards de operaciones) deben estar siempre disponibles.
- **No hay telemetría ni logging centralizado** — esta es una necesidad explícita del equipo de Tecnología.

### Restricciones de paquetes compartidos

- `@repo/shared-types` es el único paquete compartido actualmente, y solo exporta tipos base.
- No hay un mecanismo de publicación de paquetes (todo es privado y local).
- No hay workspace manager configurado; las referencias entre proyectos se gestionan manualmente.

---

## 📐 Patrones y Convenciones

### Nomenclatura

- **Archivos:** camelCase para archivos de código (`search.ts`, `mockData.ts`), kebab-case para documentación y config (`tsconfig.json`, `eslint.config.mjs`).
- **Interfaces y tipos:** PascalCase (`Product`, `Shipment`, `BaseEntity`).
- **Funciones:** camelCase con nombre descriptivo del verbo + objeto (`findProductBySKU`, `scoreCarrierForShipment`, `validateProduct`).
- **Parámetros:** camelCase, con nombres autodescriptivos (`products`, `shipment`, `carrier`).
- **Variables:** camelCase con prefijo semántico cuando hay ambigüedad (`firstProduct`, `secondProduct`, `sortedProducts`).

### Validaciones

Todas las funciones de validación siguen el patrón:

```typescript
function validateX(entity: X): { valid: boolean; errors: string[] }
```

### Scoring y selección

El motor de selección de transportista sigue el patrón:

1. `scoreCarrierForShipment()` — calcula puntuación 0-100 para un transportista dado un envío y producto.
2. `selectBestCarrier()` — itera todos los transportistas, filtra los aptos (≥50 pts) y selecciona el de menor costo.

---

*Documento generado a partir del análisis del monorepo y del Briefing interno de TrackFlow — 4Geeks Academy · AI Engineering Track*