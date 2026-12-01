# Progress — TrackFlow

> Estado actual del desarrollo del proyecto TrackFlow Tech.
> *Última actualización: 30 de noviembre de 2026*

---

## 📊 Resumen General

| Estado | Hito |
|--------|------|
| ✅ Completado | Fundación del monorepo y estructura de carpetas |
| ✅ Completado | Modelos de dominio del núcleo logístico (Product, Shipment, Carrier) |
| ✅ Completado | Utilidades funcionales del núcleo (búsqueda, filtros, scoring, validaciones) |
| ✅ Completado | Frontend: talent-pipeline-tracker (Next.js 16) |
| ✅ Completado | Paquete compartido de tipos base (@repo/shared-types) |
| ✅ Completado | Templates de agentes, skills y tests |
| ✅ Completado | Documentación fundacional (memory-bank) |
| ⬜ Pendiente | API de inventario unificada |
| ⬜ Pendiente | Motor de selección de transportista (lógica implementada, falta API) |
| ⬜ Pendiente | Pipeline de ingesta de pedidos |
| ⬜ Pendiente | Sistema de tracking unificado |
| ⬜ Pendiente | Portal público de seguimiento |
| ⬜ Pendiente | Motor de aprobación de devoluciones |
| ⬜ Pendiente | Inspección asistida por IA (visión computacional) |
| ⬜ Pendiente | Agente de experiencia del cliente (CX) |
| ⬜ Pendiente | Base de conocimiento semántica (RAG) |
| ⬜ Pendiente | Integración con CRM |
| ⬜ Pendiente | Dashboard ejecutivo global |
| ⬜ Pendiente | Telemetría y logging centralizados |
| ⬜ Pendiente | Portal interno de RR.HH. |
| ⬜ Pendiente | Agente interno de RR.HH. |
| ⬜ Pendiente | CI/CD y despliegue cloud |

---

## ✅ 1. Fundación del Monorepo

### Estructura de carpetas

Se ha establecido la estructura completa del monorepo con las siguientes carpetas raíz:

| Carpeta | Propósito | Estado |
|---------|-----------|--------|
| `agents/` | Agentes de IA | ✅ Template listo |
| `data/` | Datos del proyecto (raw, process, pipelines, eval) | ✅ Estructura creada |
| `docs/` | Documentación general | ✅ Carpeta lista |
| `infra/` | Infraestructura cloud | ✅ Carpeta lista (sin contenido) |
| `internal/` | Documentación interna | ✅ Carpeta lista |
| `mcps/` | Servidores MCP | ✅ Carpeta lista |
| `memory-bank/` | Memoria persistente del proyecto | ✅ Documentos creados |
| `packages/` | Paquetes compartidos | ✅ @repo/shared-types creado |
| `scripts/` | Scripts de utilidad | ✅ Carpeta lista |
| `services/` | Servicios backend | ✅ Carpeta lista (sin contenido) |
| `shared/` | Código compartido adicional | ✅ Carpeta lista |
| `skills/` | Skills reutilizables para agentes | ✅ Template + data-analysis + research |
| `src/` | Código fuente principal | ✅ Implementado |
| `uis/` | Aplicaciones frontend | ✅ talent-pipeline-tracker |
| `workflows/` | Workflows y automatizaciones | ✅ Carpeta lista |

### Memory Bank

| Archivo | Contenido | Estado |
|---------|-----------|--------|
| `projectbrief.md` | Descripción del negocio, problema y objetivos | ✅ Creado |
| `techContext.md` | Stack tecnológico, decisiones de arquitectura y restricciones | ✅ Creado |
| `progress.md` | Estado actual del desarrollo | ✅ Creado (este archivo) |

---

## ✅ 2. Modelos de Dominio (`src/types/models.ts`)

Se han definido 4 interfaces y 10 type aliases que cubren el núcleo del negocio logístico:

### Product
```typescript
interface Product {
  sku, name, category, weightKg, dimensions,
  warehouse, stockQuantity, minStockThreshold,
  unitCostUSD, isFragile, status
}
```
- Categorías: `"Fashion" | "Electronics" | "Cosmetics" | "Home" | "Other"`
- Ubicaciones: `"Los Angeles" | "Zaragoza"`
- Estados: `"Active" | "Low stock" | "Out of stock" | "Discontinued"`

### Shipment
```typescript
interface Shipment {
  id, sku, quantity, origin, destination,
  priority, declaredValueUSD, carrier, status, createdAt
}
```
- Prioridades: `"Standard" | "Express" | "Same-day"`
- Estados: `"Pending" | "Assigned" | "In transit" | "Delivered" | "Failed"`
- Países: `"United States" | "Spain"`

### Carrier
```typescript
interface Carrier {
  id, name, operatesIn[], baseRateUSD,
  ratePerKgUSD, ratePerKmUSD, avgDeliveryDays,
  onTimeRate, maxWeightKg, handlesFragile, acceptsPriority[]
}
```

### InventoryMovement
```typescript
interface InventoryMovement {
  id, sku, warehouse, type, quantity, reason, timestamp
}
```
- Tipos: `"Inbound" | "Outbound" | "Transfer" | "Adjustment"`

### Paquete compartido (`packages/shared/types/index.ts`)

```typescript
export type Id = string;
export interface BaseEntity { id: Id; createdAt?: string; updatedAt?: string; }
```
Placeholder extensible para tipos de dominio transversales.

---

## ✅ 3. Utilidades Funcionales (`src/utils/`)

### `search.ts` — Búsquedas
| Función | Tipo | Algoritmo |
|---------|------|-----------|
| `findProductBySKU()` | Búsqueda | Lineal (O(n)), case-insensitive |
| `findShipmentById()` | Búsqueda | Lineal (O(n)) |
| `binarySearchProductByWeight()` | Búsqueda | Binaria (O(log n)) |

### `collections.ts` — Filtros y Ordenaciones
| Función | Operación |
|---------|-----------|
| `filterProductsByWarehouse()` | Filtro por almacén |
| `filterProductsByCategory()` | Filtro por categoría |
| `filterLowStockProducts()` | Filtro por stock ≤ umbral mínimo |
| `sortProductsByStock()` | Ordenación asc/desc por cantidad de stock |
| `sortCarriersByReliability()` | Ordenación asc/desc por tasa de puntualidad |

### `transformations.ts` — Motor de Scoring, Costes y Agregaciones

**Motor de selección de transportista:**
| Función | Propósito |
|---------|-----------|
| `calculateShippingCost()` | Coste total = base + (peso × tarifa/kg) + (distancia × tarifa/km), con multiplicador por prioridad (Standard ×1, Express ×1.3, Same-day ×1.6) |
| `scoreCarrierForShipment()` | Scoring 0-100 basado en 5 factores (destino, peso, prioridad, fragilidad, puntualidad) |
| `selectBestCarrier()` | Filtra transportistas aptos (score ≥ 50) y selecciona el de menor costo |

**Agregaciones y reportes:**
| Función | Propósito |
|---------|-----------|
| `countProductsByCategory()` | Conteo de productos por categoría |
| `calculateTotalInventoryValue()` | Valor total del inventario |
| `calculateAverageShipmentDistance()` | Distancia promedio de envíos |
| `groupShipmentsByStatus()` | Envíos agrupados por estado |
| `findTopCarriers()` | Top N transportistas por número de envíos |

### `validations.ts` — Validaciones de Negocio

| Función | Reglas validadas |
|---------|-----------------|
| `validateProduct()` | 9 reglas: SKU, nombre, peso > 0, dimensiones > 0, stock ≥ 0, umbral ≥ 0, coste > 0 |
| `validateShipment()` | 9 reglas: ID, SKU, cantidad > 0 entero, ciudad, código postal, distancia ≥ 0, valor declarado, fecha, carrier requerido según estado |
| `validateCarrier()` | 10 reglas: ID, nombre, opera en ≥ 1 país, tarifas ≥ 0, días entrega > 0, puntualidad 0-100, peso máximo > 0, prioridades ≥ 1 |

---

## ✅ 4. Frontend — talent-pipeline-tracker

Aplicación Next.js 16 para el **seguimiento de candidatos** del proceso de selección de TrackFlow.

### Rutas implementadas

| Ruta | Componente | Propósito |
|------|-----------|-----------|
| `/` | `page.tsx` | Página principal |
| `/candidates/new` | `page.tsx` | Formulario de nuevo candidato |
| `/candidates/[id]` | `page.tsx` | Detalle de candidato |
| `/candidates/[id]/edit` | `page.tsx` | Edición de candidato |

### Componentes

| Componente | Propósito |
|-----------|-----------|
| `candidate-list.tsx` | Listado de candidatos |
| `candidate-form.tsx` | Formulario de alta/edición |
| `candidate-interactions.tsx` | Interacciones y notas del candidato |

### Tipos de dominio (`types/candidate.ts`)

| Tipo | Descripción |
|------|-------------|
| `Candidate` | Datos completos del candidato (13 campos) |
| `CandidateNote` | Nota asociada a un candidato |
| `CandidateCreateRequest` | Payload de creación |
| `CandidateUpdateRequest` | Payload de actualización |
| `CandidatePatchRequest` | Payload de parche (status/stage) |
| `CandidateListResponse` | Respuesta paginada del listado |
| `ApiErrorResponse` | Respuesta de error estándar |

### API Layer (`lib/api.ts`)

| Función | Propósito |
|---------|-----------|
| `recordsApiUrl()` | Construye URLs absolutas de la API desde `NEXT_PUBLIC_API_URL` |
| `apiErrorMessage()` | Extrae mensajes de error legibles de respuestas HTTP fallidas |

### Configuración

- **Next.js 16** con Turbopack + `@tailwindcss/turbopack` para CSS.
- **ESLint 9** con `eslint-config-next/core-web-vitals` y `eslint-config-next/typescript`.
- **Tailwind CSS 4.3.3**.
- Path alias `@/*`.

---

## ✅ 5. Skills y Agentes

### Skills implementados

| Skill | Descripción |
|-------|-------------|
| `data-analysis/` | Analítica de datos con script `pandas_clean.py` y recursos (`common_metrics.md`) |
| `research/` | Skill de investigación con templates y ejemplos |
| `code-review/` | Skill de revisión de código (carpeta creada) |

### Templates

| Template | Descripción |
|----------|-------------|
| `agents/_template/` | Template de agente Python con estructura de tests |
| `skills/_template/` | Template SKILL.md con ejemplos, recursos y scripts |

---

## ⬜ 6. Próximos Pasos (Pendiente)

### Prioridad alta — Operaciones de Almacén
- [ ] **API de inventario unificada** — Endpoint REST que consulte stock en tiempo real de cualquier SKU en Los Ángeles y Zaragoza.
- [ ] **Pipeline de ingesta de pedidos** — Parseo automático de correos electrónicos con pedidos entrantes.
- [ ] **Dashboard de operaciones de almacén** — Visibilidad del inventario global.

### Prioridad alta — Última Milla
- [ ] **API del motor de selección de transportista** — Exponer como endpoint el algoritmo ya implementado en `transformations.ts`.
- [ ] **Endpoint de tracking unificado** — Agregar estado de envíos desde múltiples transportistas.
- [ ] **Portal público de seguimiento** — Para que los destinatarios consulten sus envíos.
- [ ] **Dashboard de rendimiento de transportistas** — KPIs de puntualidad, incidencias y costes.

### Prioridad media — Logística Inversa
- [ ] **Motor de aprobación automática de devoluciones** — Reglas configurables por cliente.
- [ ] **Flujo de recogida automatizado** — Aprobación → etiqueta → programación con transportista.
- [ ] **Sistema de inspección asistida por IA** — Clasificación del estado del producto a partir de fotos.
- [ ] **Dashboard de devoluciones** — Análisis de patrones y productos más devueltos.

### Prioridad media — Experiencia del Cliente
- [ ] **Agente CX de primera línea** — Resolución automática de consultas de seguimiento y devoluciones.
- [ ] **Base de conocimiento semántica** — Indexación para RAG en español e inglés.
- [ ] **Sistema de tickets unificado** — Centralización de consultas B2B y B2C.
- [ ] **Dashboard de CX en tiempo real** — Con análisis de sentimiento.

### Prioridad media — Comercial
- [ ] **Integración con CRM** — Perfiles de cliente unificados.
- [ ] **Generación automática de informes PDF** — Para clientes.
- [ ] **Dashboard de salud de clientes** — Puntuación de riesgo de renovación.
- [ ] **Agente comercial** — Sugerencia de servicios a prospectos.

### Prioridad baja — Personas
- [ ] **Flujo de incorporación estructurado** — Con comprobaciones de comprensión.
- [ ] **Portal interno de RR.HH.** — Vacaciones y consulta de políticas.
- [ ] **Dashboard de indicadores de Personas** — Por país.
- [ ] **Agente interno de RR.HH.** — Respuesta a preguntas sobre políticas.

### Prioridad baja — Tecnología / Transversal
- [ ] **Telemetría y logging centralizados** — Para los dos países.
- [ ] **Pipeline de datos** — Que alimente todos los dashboards.
- [ ] **Monitorización en tiempo real** — Con alertas automáticas.
- [ ] **Agente de documentación técnica**.
- [ ] **Automatización de operaciones** — Backups, health checks, notificaciones.
- [ ] **Dashboard ejecutivo global** — KPIs en tiempo real para el CEO.
- [ ] **Informe semanal automático** — Generado cada lunes a las 7:00.
- [ ] **Asistente de IA ejecutivo** — Consultas en lenguaje natural.
- [ ] **CI/CD** — Pipeline de integración y despliegue continuo.
- [ ] **Despliegue cloud** — Infraestructura en producción.

---

## 📈 KPIs de Progreso

| Métrica | Valor |
|---------|-------|
| **Archivos totales del monorepo** | ~45 archivos distribuidos en 19 carpetas raíz |
| **Líneas de código (src/)** | ~450 líneas TypeScript (modelos + utilidades) |
| **Módulos de utilidades** | 4 (search, collections, transformations, validations) |
| **Funciones implementadas** | 19 (3 búsqueda + 5 filtros/ordenación + 8 transformaciones + 3 validaciones) |
| **Modelos de dominio** | 4 (Product, Shipment, Carrier, InventoryMovement) |
| **UIs implementadas** | 1 (talent-pipeline-tracker — Next.js 16) |
| **Skills implementados** | 3 (data-analysis, research, code-review) |
| **Paquetes compartidos** | 1 (@repo/shared-types) |
| **Departamentos cubiertos** | 1/8 con código operativo (Última Milla — motor de transportistas) |
| **Documentación fundacional** | 3/3 archivos (projectbrief, techContext, progress) |

---

## 🧭 Roadmap Visual

```
Fase 1 — Fundación (COMPLETADA)
├── Monorepo + estructura de carpetas
├── Modelos de dominio (Product, Shipment, Carrier)
├── Utilidades del núcleo logístico
├── Frontend talent-pipeline-tracker
├── Templates de agentes y skills
└── Memory Bank (projectbrief, techContext, progress)

Fase 2 — APIs y Servicios (SIGUIENTE)
├── API de inventario unificada
├── API del motor de selección de transportista
├── Endpoint de tracking unificado
├── Pipeline de ingesta de pedidos
└── Servicios backend en services/

Fase 3 — Dashboards y Frontends
├── Dashboard de operaciones de almacén
├── Dashboard de rendimiento de transportistas
├── Portal público de seguimiento
├── Dashboard de devoluciones
└── Dashboard ejecutivo global

Fase 4 — IA y Automatización
├── Motor de aprobación automática de devoluciones
├── Inspección asistida por IA (visión computacional)
├── Agente CX de primera línea
├── Base de conocimiento semántica (RAG)
├── Agente comercial
└── Agente interno de RR.HH.

Fase 5 — Infraestructura y Operaciones
├── Telemetría y logging centralizados
├── Monitorización en tiempo real
├── Pipeline de datos unificado
├── CI/CD
└── Despliegue cloud
```

---

*Documento de seguimiento del proyecto TrackFlow Tech — 4Geeks Academy · AI Engineering Track*