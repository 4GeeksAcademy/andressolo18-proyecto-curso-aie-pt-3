# Scoring de Transportistas — Referencia

> Documento de referencia para el cálculo de puntuación y costes en la
> selección de transportistas de TrackFlow.

---

## Hard Gates (Requisitos Obligatorios)

Antes de calcular el scoring, el carrier DEBE pasar **los 3 hard gates**.
Si falla cualquiera, es rechazado **sin evaluar score**.

| Hard Gate | Condición | Consecuencia |
|-----------|-----------|--------------|
| **País destino** | `carrier.operatesIn` debe incluir `shipment.destination.country` | Rechazado: "No opera en el país de destino." |
| **Prioridad** | `carrier.acceptsPriority` debe incluir `shipment.priority` | Rechazado: "Prioridad 'X' no aceptada." |
| **Peso máximo** | Peso total (peso × cantidad) ≤ `carrier.maxWeightKg` | Rechazado: "Peso supera el máximo." |

## Fórmula de Scoring (0–100) — solo para carriers que pasan hard gates

```
score = destino (20) + peso (20) + prioridad (15) + fragilidad (15) + onTimeRate × 0.3 (≤30)
```

### Desglose por factor

| Factor | Peso máx. | Notas |
|--------|-----------|-------|
| **Destino** | 20 ptos | Siempre 20 si pasó el hard gate |
| **Peso** | 20 ptos | Siempre 20 si pasó el hard gate |
| **Prioridad** | 15 ptos | Siempre 15 si pasó el hard gate |
| **Fragilidad** | 15 ptos | `!product.isFragile \|\| carrier.handlesFragile` → 15 si sí, 0 si no |
| **Puntualidad** | ≤30 ptos | `carrier.onTimeRate × 0.3` (ej: 85% → 25.5 ptos) |

> **Umbral de aptitud:** score ≥ 50. Por debajo, el transportista no se considera.

---

## Fórmula de Coste Total

```
costeBase = baseRateUSD + (weightKg × ratePerKgUSD × quantity) + (distanceKm × ratePerKmUSD)

costeTotal = costeBase × multiplicadorPrioridad
```

### Multiplicadores por prioridad

| Prioridad | Multiplicador |
|-----------|---------------|
| Standard  | × 1.0 |
| Express   | × 1.3 |
| Same-day  | × 1.6 |

---

## Ejemplo ilustrativo

### Envío: Express a Madrid (España)
- **Producto:** Zapatillas (0.8 kg, no frágil)
- **Cantidad:** 10 unidades
- **Distancia:** 350 km
- **Prioridad:** Express

### Carrier A — UPS España
| Atributo | Valor |
|----------|-------|
| `operatesIn` | `["Spain"]` |
| `maxWeightKg` | 50 |
| `acceptsPriority` | `["Standard", "Express"]` |
| `handlesFragile` | `true` |
| `onTimeRate` | 92 |
| `baseRateUSD` | 5.00 |
| `ratePerKgUSD` | 1.20 |
| `ratePerKmUSD` | 0.05 |

**Cálculo:**

| Factor | Puntos | Cálculo |
|--------|--------|---------|
| Destino | 20 | Spain está en operatesIn |
| Peso | 20 | 8 kg ≤ 50 kg |
| Prioridad | 15 | Express aceptada |
| Fragilidad | 15 | No frágil |
| Puntualidad | 27.6 | 92 × 0.3 |
| **Score** | **97.6** | |

| Concepto | Importe |
|----------|---------|
| Base | 5.00 |
| Peso | 0.8 × 1.20 × 10 = 9.60 |
| Distancia | 350 × 0.05 = 17.50 |
| Subtotal | 32.10 |
| Multiplicador Express | × 1.3 |
| **Coste total** | **41.73 USD** |

---

## Reglas de validación de carriers

Antes de evaluar, el carrier DEBE pasar `validateCarrier()`:

| Regla | Condición |
|-------|-----------|
| ID | No vacío |
| Nombre | No vacío |
| `operatesIn` | ≥ 1 país |
| `baseRateUSD` | ≥ 0 |
| `ratePerKgUSD` | ≥ 0 |
| `ratePerKmUSD` | ≥ 0 |
| `avgDeliveryDays` | > 0 |
| `onTimeRate` | 0–100 |
| `maxWeightKg` | > 0 |
| `acceptsPriority` | ≥ 1 prioridad |

> Fuente: `src/utils/validations.ts` → `validateCarrier()`