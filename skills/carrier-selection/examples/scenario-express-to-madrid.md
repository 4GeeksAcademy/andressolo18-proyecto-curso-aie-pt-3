# Ejemplo: Envío Express a Madrid

> Demostración completa de la skill Carrier Selection con datos realistas.

---

## Contexto

TrackFlow debe enviar 10 pares de zapatillas (0.8 kg c/u) desde el almacén
de Zaragoza a un cliente en Madrid (350 km). El cliente solicita prioridad
**Express** y el producto **no es frágil**.

---

## Inputs

### `shipment`

```json
{
  "id": "SH-2024-8821",
  "sku": "SHOE-BLK-42",
  "quantity": 10,
  "origin": "Zaragoza",
  "destination": {
    "city": "Madrid",
    "country": "Spain",
    "postalCode": "28001",
    "distanceKm": 350
  },
  "priority": "Express",
  "declaredValueUSD": 800.00,
  "carrier": null,
  "status": "Pending",
  "createdAt": "2026-12-02"
}
```

### `product`

```json
{
  "sku": "SHOE-BLK-42",
  "name": "Zapatillas Running Pro",
  "category": "Fashion",
  "weightKg": 0.8,
  "isFragile": false,
  "status": "Active"
}
```

### `carriers`

| ID | Nombre | operaEn | base | kg | km | días | onTime | maxKg | Frágil | Prioridades |
|----|--------|---------|------|----|-----|-------|--------|-------|--------|-------------|
| CAR-UPS | UPS España | Spain | 5.00 | 1.20 | 0.05 | 3 | 92 | 50 | Sí | Standard, Express |
| CAR-FDX | FedEx España | Spain | 6.50 | 1.10 | 0.06 | 2 | 88 | 40 | Sí | Standard, Express, Same-day |
| CAR-DHL | DHL España | Spain | 4.50 | 1.30 | 0.04 | 4 | 95 | 60 | Sí | Standard |
| CAR-MRW | MRW España | Spain | 3.00 | 0.90 | 0.07 | 3 | 78 | 30 | No | Standard, Express |

---

## Ejecución paso a paso

### Paso 1: Pasar Hard Gates

Antes de calcular el scoring, cada carrier debe pasar **3 hard gates**:

| Carrier | País destino | Prioridad Express | Peso ≤ máx. | ¿Pasa? |
|---------|-------------|-------------------|-------------|--------|
| UPS | Spain ✅ | Express ✅ | 8 ≤ 50 ✅ | ✅ Pasa |
| FedEx | Spain ✅ | Express ✅ | 8 ≤ 40 ✅ | ✅ Pasa |
| **DHL** | Spain ✅ | **Express ❌** (solo Standard) | 8 ≤ 60 ✅ | **❌ RECHAZADO** |
| MRW | Spain ✅ | Express ✅ | 8 ≤ 30 ✅ | ✅ Pasa |

> **DHL** es rechazado en el hard gate de prioridad: solo acepta Standard,
> pero el envío solicita Express. No se calcula su score.

### Paso 2: Evaluar scoring de los que pasan hard gates

#### UPS España

| Factor | Puntos | Nota |
|--------|--------|------|
| Destino | 20 ✅ | Pasó hard gate |
| Peso | 20 ✅ | Pasó hard gate |
| Prioridad | 15 ✅ | Pasó hard gate |
| Fragilidad | 15 ✅ | Producto no frágil |
| Puntualidad | 27.6 | 92 × 0.3 |
| **Score** | **97.6** ✅ (≥ 50) |

| Coste | Importe |
|-------|---------|
| Base | $5.00 |
| Peso | 0.8 × 1.20 × 10 = $9.60 |
| Distancia | 350 × 0.05 = $17.50 |
| Subtotal | $32.10 |
| × 1.3 (Express) | **$41.73** |

#### FedEx España

| Factor | Puntos | Nota |
|--------|--------|------|
| Destino | 20 ✅ | Pasó hard gate |
| Peso | 20 ✅ | Pasó hard gate |
| Prioridad | 15 ✅ | Pasó hard gate |
| Fragilidad | 15 ✅ | Producto no frágil |
| Puntualidad | 26.4 | 88 × 0.3 |
| **Score** | **96.4** ✅ (≥ 50) |

| Coste | Importe |
|-------|---------|
| Base | $6.50 |
| Peso | 0.8 × 1.10 × 10 = $8.80 |
| Distancia | 350 × 0.06 = $21.00 |
| Subtotal | $36.30 |
| × 1.3 (Express) | **$47.19** |

#### MRW España

| Factor | Puntos | Nota |
|--------|--------|------|
| Destino | 20 ✅ | Pasó hard gate |
| Peso | 20 ✅ | Pasó hard gate |
| Prioridad | 15 ✅ | Pasó hard gate |
| Fragilidad | 15 ✅ | No frágil |
| Puntualidad | 23.4 | 78 × 0.3 |
| **Score** | **93.4** ✅ (≥ 50) |

| Coste | Importe |
|-------|---------|
| Base | $3.00 |
| Peso | 0.8 × 0.90 × 10 = $7.20 |
| Distancia | 350 × 0.07 = $24.50 |
| Subtotal | $34.70 |
| × 1.3 (Express) | **$41.73** |

---

### Paso 3: Elegibles ordenados por coste

| # | Carrier | Score | Coste |
|---|---------|-------|-------|
| 1 | **UPS España** | 97.6 | **$41.73** ← Recomendado |
| 2 | MRW España | 93.4 | $45.11 |
| 3 | FedEx España | 96.4 | $47.19 |

> UPS y MRW empatan en coste para Express ($41.73). UPS se recomienda por
> tener el score más alto (97.6 vs 93.4) y mejor tasa de puntualidad (92% vs 78%).

### Paso 4: Resultado

```json
{
  "recommendation": {
    "carrier": { "id": "CAR-UPS", "name": "UPS España", ... },
    "score": 97.6,
    "cost": 41.73,
    "costBreakdown": {
      "base": 5.00,
      "weight": 9.60,
      "distance": 17.50,
      "priority_multiplier": 1.3
    }
  },
  "alternatives": [
    { "carrier": { "id": "CAR-MRW", "name": "MRW España", ... }, "score": 93.4, "cost": 45.11 },
    { "carrier": { "id": "CAR-FDX", "name": "FedEx España", ... }, "score": 96.4, "cost": 47.19 }
  ],
  "summary": {
    "totalCandidates": 4,
    "eligibleCount": 3,
    "cheapestCost": 41.73,
    "fastestDeliveryDays": 2
  },
  "rejected": [
    { "carrierId": "CAR-DHL", "reason": "Prioridad 'Express' no aceptada por este transportista (solo: Standard)." }
  ]
}
```

---

## Verificación de criterios de aceptación

| Criterio | ¿Cumple? | Evidencia |
|----------|-----------|-----------|
| **CA1** — Evaluación completa | ✅ | 4 evaluados: 3 elegibles + 1 rechazado (DHL por hard gate) |
| **CA2** — Scoring por algoritmo | ✅ | Cada carrier elegible tiene desglose de 5 factores |
| **CA3** — Filtro por umbral | ✅ | Todos los elegibles tienen score ≥ 50 |
| **CA4** — Menor coste | ✅ | UPS ($41.73) es el más barato entre elegibles (empata con MRW pero tiene mejor score) |
| **CA5** — Desglose transparente | ✅ | Base + peso + distancia + multiplicador visibles en costBreakdown |
| **CA6** — Caso sin elegibles | N/A | Hay 3 elegibles |
| **CA7** — Restricciones | N/A | No se aplicaron constraints adicionales |
| **CA8** — Determinismo | ✅ | Mismos inputs → mismo resultado |

---

## Notas

- **DHL es descartado por hard gate**: aunque operaría en España y tendría
  buen score, no acepta Express. Si el envío fuera Standard, DHL pasaría el
  hard gate y sería el más barato ($28.90).
- **UPS vs MRW**: ambos ofrecen el mismo coste ($41.73). UPS gana por score
  (97.6 vs 93.4) y puntualidad (92% vs 78%). MRW además tiene menor peso
  máximo (30 kg), lo que lo hace menos escalable.
- **FedEx** es el más rápido (2 días) pero cuesta ~$5.50 más que UPS. Si el
  cliente prioriza velocidad sobre coste, FedEx sería la alternativa a
  considerar.