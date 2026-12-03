---
title: "Carrier Selection & Recommendation"
description: "Evalúa transportistas disponibles, calcula scoring y costes, y recomienda la mejor opción para un envío."
version: "1.0.0"
updated: "2026-12-02"
author: "TrackFlow Tech — Last Mile Domain"
---

# Carrier Selection & Recommendation

## Objetivo

> **Seleccionar el transportista óptimo para un envío** evaluando múltiples
> transportistas contra el perfil del envío (destino, peso, prioridad, fragilidad)
> y recomendando el de menor coste entre aquellos con puntuación ≥ 50/100.

Esta skill representa una **tarea recurrente del departamento de Última
Milla de TrackFlow**: Carlos Vega y sus coordinadores seleccionan manualmente
el transportista de cada envío. Esta skill automatiza el proceso de decisión
de forma transparente y explicable.

---

## Inputs

| Parámetro | Tipo | Descripción | Obligatorio |
|-----------|------|-------------|-------------|
| `shipment` | `Shipment` | Envío a evaluar (destino, prioridad, cantidad, SKU) | Sí |
| `product` | `Product` | Producto asociado (peso, fragilidad, almacén) | Sí |
| `carriers` | `Carrier[]` | Lista de transportistas disponibles para evaluar | Sí |
| `constraints` | `object` | Restricciones adicionales (opcional) | No |

### Estructura detallada de `constraints`

```typescript
interface CarrierSelectionConstraints {
  minScore?: number;         // Mínimo de scoring para considerar (default: 50)
  maxCostUSD?: number;       // Coste máximo permitido
  preferredCarrierIds?: string[];  // IDs de transportistas preferidos
  excludedCarrierIds?: string[];   // IDs de transportistas excluidos
  requiredOnTimeRate?: number;     // Tasa de puntualidad mínima (0-100)
}
```

---

## Output

```typescript
interface CarrierSelectionResult {
  recommendation: {                    // Transportista recomendado (o null si ninguno es apto)
    carrier: Carrier;
    score: number;                    // Puntuación 0–100
    cost: number;                     // Coste total estimado (USD)
    costBreakdown: {                  // Desglose del coste
      base: number;
      weight: number;
      distance: number;
      priorityMultiplier: number;
    };
  } | null;
  alternatives: Array<{               // Otros transportistas aptos ordenados por coste
    carrier: Carrier;
    score: number;
    cost: number;
  }>;
  summary: {
    totalCandidates: number;          // Total de transportistas evaluados
    eligibleCount: number;            // Aptos (score ≥ mínimo)
    cheapestCost: number | null;      // Coste más bajo entre aptos
    fastestDeliveryDays: number | null; // Entrega más rápida entre aptos
  };
  rejected: Array<{                   // Transportistas descartados y motivo
    carrierId: string;
    reason: string;
  }>;
}
```

---

## Criterios de Aceptación

Los siguientes criterios DEBEN cumplirse para que la skill se considere
ejecutada correctamente:

### 🔲 CA1 — Evaluación completa de todos los candidatos
- **Condición:** Se evaluaron TODOS los transportistas provistos en `carriers`.
- **Verificación:** `summary.totalCandidates === carriers.length` y
  `rejected.length + alternatives.length + (recommendation !== null ? 1 : 0) === carriers.length`.

### 🔲 CA2 — Scoring según algoritmo documentado
- **Condición:** Cada transportista recibió una puntuación usando la fórmula:
  `destino (20) + peso (20) + prioridad (15) + fragilidad (15) + onTimeRate × 0.3 (≤30)`.
- **Verificación:** Para cada transportista evaluado, la puntuación está entre
  0 y 100 y se desglosa en los 5 factores.

### 🔲 CA3 — Filtro por umbral de aptitud
- **Condición:** Solo transportistas con `score ≥ minScore` (default: 50)
  se consideran elegibles.
- **Verificación:** Todo transportista en `alternatives` o `recommendation`
  tiene `score ≥ 50`. Todo transportista en `rejected` por score bajo tiene
  `reason` que especifica "Score insuficiente: X.X/100".

### 🔲 CA4 — Selección por menor coste
- **Condición:** El `recommendation` es el transportista con el menor coste
  entre todos los elegibles.
- **Verificación:** Si hay múltiples elegibles, `recommendation.cost`
  es `≤` que el coste de cualquier `alternative`.

### 🔲 CA5 — Desglose de costes transparente
- **Condición:** El coste total se desglosa en: base + peso + distancia,
  con multiplicador de prioridad aplicado.
- **Verificación:** `cost = (base + weight + distance) × multiplier`.
  Los valores intermedios son visibles en `costBreakdown`.

### 🔲 CA6 — Manejo de casos sin elegibles
- **Condición:** Si ningún transportista alcanza el umbral mínimo de score,
  o si todos son filtrados por restricciones.
- **Verificación:** `recommendation` es `null`, `alternatives` está vacío,
  y `summary.eligibleCount === 0`. Cada `rejected` incluye el motivo.

### 🔲 CA7 — Respeto de restricciones adicionales
- **Condición:** Si se proveen `constraints`, se aplican correctamente.
- **Verificación:**
  - `maxCostUSD`: ningún elegible tiene coste > maxCostUSD.
  - `preferredCarrierIds`: si hay elegibles preferidos, el recomendado está
    entre ellos (o si ninguno es elegible, se documenta en `rejected`).
  - `excludedCarrierIds`: ningún transportista excluido aparece en
    `recommendation` ni `alternatives`.
  - `requiredOnTimeRate`: todos los elegibles tienen `onTimeRate ≥ requiredOnTimeRate`.

### 🔲 CA8 — Salida determinista
- **Condición:** Dados los mismos inputs, la salida es idéntica.
- **Verificación:** Ejecutando la skill dos veces con los mismos datos,
  `JSON.stringify(result)` produce el mismo valor.

---

## Flujo de trabajo del agente

```
1. RECIBIR inputs (shipment, product, carriers, [constraints])
   │
2. PRE-FILTRAR carriers según excludedCarrierIds y requiredOnTimeRate
   │
3. PARA CADA carrier:
   ├── 3a. Evaluar HARD GATES (requisitos obligatorios):
   │   ├── ¿Opera en el país de destino?  → NO → rejected
   │   ├── ¿Acepta la prioridad solicitada? → NO → rejected
   │   └── ¿Soporta el peso total?          → NO → rejected
   │
   └── 3b. Si pasa los HARD GATES:
        ├── Calcular score (5 factores)
        ├── Si score < minScore → rejected con motivo
        └── Si score ≥ minScore:
             ├── Calcular coste total con desglose
             └── Añadir a candidates
   │
4. APLICAR filtros adicionales (preferredCarrierIds, maxCostUSD)
   │
5. ORDENAR elegibles por coste ascendente
   │
6. SELECCIONAR recommendation = primero de la lista
   │
7. CONSTRUIR resultado final
   │
8. VERIFICAR aceptación (CA1–CA8)
   │
9. ENTREGAR resultado
```

### Reglas de hard gate (requisitos obligatorios)

| Hard Gate | Condición | Consecuencia si no cumple |
|-----------|-----------|---------------------------|
| **País destino** | `carrier.operatesIn` debe incluir el país del envío | Rechazado inmediatamente, sin evaluación de score |
| **Prioridad** | `carrier.acceptsPriority` debe incluir la prioridad del envío | Rechazado inmediatamente |
| **Peso máximo** | Peso total (peso × cantidad) ≤ `carrier.maxWeightKg` | Rechazado inmediatamente |

Estos gates reflejan la realidad operativa: si un transportista no opera en
el país de destino o no ofrece el nivel de servicio requerido, no puede
entregar el paquete independientemente de su puntuación.

---

## Compatibilidad con el monorepo

Esta skill se apoya en la lógica ya implementada en:

| Archivo | Contenido relevante |
|---------|---------------------|
| `src/utils/transformations.ts` | `calculateShippingCost()`, `scoreCarrierForShipment()`, `selectBestCarrier()` |
| `src/types/models.ts` | Interfaces `Shipment`, `Product`, `Carrier` |
| `src/utils/validations.ts` | `validateCarrier()` |

Se puede invocar la skill directamente (siguiendo el flujo manualmente) o
usar el script auxiliar en `scripts/select_carrier.py`.

---

## Uso con el agente

Cuando el usuario solicite "elige el mejor transportista para este envío"
o similar, el agente DEBE:

1. Cargar esta skill.
2. Solicitar los datos del envío, producto y lista de transportistas (si no
   están disponibles, pedirlos al usuario).
3. Ejecutar el flujo documentado.
4. Verificar los criterios de aceptación CA1–CA8.
5. Presentar el resultado como una tabla Markdown con la recomendación,
   alternativas, desglose de costes y transportistas rechazados.

---

## Historial de versiones

| Versión | Fecha | Cambios |
|---------|-------|---------|
| 1.0.0 | 2026-12-02 | Versión inicial. |