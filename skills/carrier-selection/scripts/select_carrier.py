"""
select_carrier.py — Carrier Selection & Recommendation (CLI helper)

Interactive CLI that evaluates carriers for a shipment and outputs a structured
recommendation with scoring breakdown and cost estimation.

Usage:
    python select_carrier.py                          # Interactive mode
    python select_carrier.py < input.json             # Batch from stdin
    python select_carrier.py --help                   # This message

Input JSON format (stdin batch):
{
  "shipment": { ... },
  "product": { ... },
  "carriers": [ ... ],
  "constraints": { ... }           // optional
}
"""

import json
import sys
from dataclasses import dataclass, field, asdict
from typing import Any


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class CostBreakdown:
    base: float = 0.0
    weight: float = 0.0
    distance: float = 0.0
    priority_multiplier: float = 1.0

    @property
    def subtotal(self) -> float:
        return self.base + self.weight + self.distance

    @property
    def total(self) -> float:
        return round(self.subtotal * self.priority_multiplier, 2)


@dataclass
class CarrierEvaluation:
    carrier_id: str
    carrier_name: str
    score: float = 0.0
    breakdown: dict = field(default_factory=dict)
    cost: float = 0.0
    cost_breakdown: CostBreakdown = field(default_factory=CostBreakdown)
    eligible: bool = False
    rejection_reason: str = ""


# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------

def _country_code(country: str) -> str:
    """Normalise country string."""
    mapping = {
        "united states": "us",
        "spain": "es",
        "ee.uu.": "us",
        "usa": "us",
        "españa": "es",
    }
    return mapping.get(country.strip().lower(), country.strip().lower())


def evaluate_carrier(
    carrier: dict,
    shipment: dict,
    product: dict,
    quantity: int,
    min_score: float = 50.0,
) -> CarrierEvaluation:
    """Evaluate one carrier and return a CarrierEvaluation."""
    ev = CarrierEvaluation(
        carrier_id=carrier.get("id", "?"),
        carrier_name=carrier.get("name", "?"),
    )

    # --- Hard gates (requirements the carrier MUST meet) ---
    weight_kg = product.get("weightKg", 0)
    total_weight = weight_kg * quantity

    # Hard gate 1: Destination country
    dest_country = _country_code(shipment.get("destination", {}).get("country", ""))
    operates_in = [_country_code(c) for c in carrier.get("operatesIn", [])]
    if dest_country not in operates_in:
        ev.eligible = False
        ev.rejection_reason = (
            f"No opera en el país de destino '{shipment.get('destination', {}).get('country', '?')}'."
        )
        return ev

    # Hard gate 2: Priority/Service level
    priority = shipment.get("priority", "Standard")
    accepts = carrier.get("acceptsPriority", [])
    if priority not in accepts:
        ev.eligible = False
        ev.rejection_reason = (
            f"Prioridad '{priority}' no aceptada por este transportista "
            f"(solo: {', '.join(accepts)})."
        )
        return ev

    # Hard gate 3: Weight capacity
    max_weight = float(carrier.get("maxWeightKg", 0))
    if total_weight > max_weight:
        ev.eligible = False
        ev.rejection_reason = (
            f"Peso total {total_weight}kg supera el máximo de {max_weight}kg."
        )
        return ev

    # --- Scoring (for carriers that pass hard gates) ---
    score_dest = 20.0  # passed hard gate → full points

    score_weight = 20.0  # passed hard gate → full points

    score_priority = 15.0  # passed hard gate → full points

    # Fragility
    is_fragile = product.get("isFragile", False)
    handles_fragile = carrier.get("handlesFragile", False)
    score_fragile = 15.0 if (not is_fragile or handles_fragile) else 0.0

    # On-time rate
    on_time = float(carrier.get("onTimeRate", 0))
    score_ontime = round(on_time * 0.3, 2)

    score = round(score_dest + score_weight + score_priority + score_fragile + score_ontime, 2)

    ev.score = score
    ev.breakdown = {
        "destination": score_dest,
        "weight": score_weight,
        "priority": score_priority,
        "fragility": score_fragile,
        "on_time_rate": score_ontime,
    }

    # --- Eligibility threshold ---
    if score < min_score:
        ev.eligible = False
        ev.rejection_reason = f"Score insuficiente: {score}/{min_score}"
        # Still compute cost for reference
        _compute_cost(ev, carrier, shipment, product, quantity)
        return ev

    # --- Cost ---
    _compute_cost(ev, carrier, shipment, product, quantity)
    ev.eligible = True
    return ev


def _compute_cost(ev: CarrierEvaluation, carrier: dict, shipment: dict, product: dict, quantity: int) -> None:
    """Compute cost breakdown for a carrier."""
    base = float(carrier.get("baseRateUSD", 0))
    rate_kg = float(carrier.get("ratePerKgUSD", 0))
    rate_km = float(carrier.get("ratePerKmUSD", 0))
    weight_kg = float(product.get("weightKg", 0))
    distance_km = float(shipment.get("destination", {}).get("distanceKm", 0))

    priority_mult = {"Standard": 1.0, "Express": 1.3, "Same-day": 1.6}.get(
        shipment.get("priority", "Standard"), 1.0
    )

    weight_cost = round(weight_kg * rate_kg * quantity, 2)
    distance_cost = round(distance_km * rate_km, 2)

    cb = CostBreakdown(
        base=base,
        weight=weight_cost,
        distance=distance_cost,
        priority_multiplier=priority_mult,
    )
    ev.cost_breakdown = cb
    ev.cost = cb.total


def select_carrier(
    shipment: dict,
    product: dict,
    carriers: list[dict],
    constraints: dict | None = None,
) -> dict:
    """Main skill entry point. Returns the full CarrierSelectionResult."""
    constraints = constraints or {}
    min_score = float(constraints.get("minScore", 50))
    max_cost = constraints.get("maxCostUSD")
    preferred_ids = [p.lower() for p in constraints.get("preferredCarrierIds", [])]
    excluded_ids = [e.lower() for e in constraints.get("excludedCarrierIds", [])]
    required_ontime = constraints.get("requiredOnTimeRate")

    quantity = int(shipment.get("quantity", 1))

    evaluations: list[CarrierEvaluation] = []
    rejected: list[dict] = []

    for carrier in carriers:
        cid = carrier.get("id", "")

        # Pre-filter: excluded
        if cid.lower() in excluded_ids:
            rejected.append({"carrierId": cid, "reason": "Transportista excluido por restricción."})
            continue

        # Pre-filter: on-time rate
        if required_ontime is not None and float(carrier.get("onTimeRate", 0)) < required_ontime:
            rejected.append({
                "carrierId": cid,
                "reason": f"Tasa de puntualidad {carrier.get('onTimeRate', 'N/A')} menor que mínimo {required_ontime}.",
            })
            continue

        ev = evaluate_carrier(carrier, shipment, product, quantity, min_score)
        evaluations.append(ev)

        if not ev.eligible:
            rejected.append({"carrierId": ev.carrier_id, "reason": ev.rejection_reason})
            continue

    # Filter post-scoring constraints
    eligible = [ev for ev in evaluations if ev.eligible]

    if max_cost is not None:
        over_budget = [ev for ev in eligible if ev.cost > max_cost]
        eligible = [ev for ev in eligible if ev.cost <= max_cost]
        for ev in over_budget:
            rejected.append({
                "carrierId": ev.carrier_id,
                "reason": f"Coste ${ev.cost} supera el máximo de ${max_cost}.",
            })

    # Re-rank by cost ascending
    eligible.sort(key=lambda ev: ev.cost)

    # Preferred carriers
    if preferred_ids:
        preferred_eligible = [ev for ev in eligible if ev.carrier_id.lower() in preferred_ids]
        if preferred_eligible:
            preferred_eligible.sort(key=lambda ev: ev.cost)
            # Move preferred to front, keeping order
            others = [ev for ev in eligible if ev.carrier_id.lower() not in preferred_ids]
            eligible = preferred_eligible + others

    # Build result
    recommendation = None
    alternatives = []

    if eligible:
        best = eligible[0]
        recommendation = {
            "carrier": _find_carrier_dict(best.carrier_id, carriers),
            "score": best.score,
            "cost": best.cost,
            "costBreakdown": asdict(best.cost_breakdown),
        }
        for ev in eligible[1:]:
            alternatives.append({
                "carrier": _find_carrier_dict(ev.carrier_id, carriers),
                "score": ev.score,
                "cost": ev.cost,
            })

    cheapest = recommendation["cost"] if recommendation else None
    fastest = _find_fastest(eligible, carriers)

    return {
        "recommendation": recommendation,
        "alternatives": alternatives,
        "summary": {
            "totalCandidates": len(carriers),
            "eligibleCount": len(eligible),
            "cheapestCost": cheapest,
            "fastestDeliveryDays": fastest,
        },
        "rejected": rejected,
    }


def _find_carrier_dict(carrier_id: str, carriers: list[dict]) -> dict | None:
    """Return the original carrier dict by id."""
    for c in carriers:
        if c.get("id") == carrier_id:
            return c
    return None


def _find_fastest(eligible: list[CarrierEvaluation], carriers: list[dict]) -> int | None:
    """Find fastest delivery days among eligible carriers."""
    if not eligible:
        return None
    fastest = None
    for ev in eligible:
        cd = _find_carrier_dict(ev.carrier_id, carriers)
        if cd:
            days = cd.get("avgDeliveryDays")
            if days is not None and (fastest is None or days < fastest):
                fastest = days
    return fastest


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _print_result(result: dict) -> None:
    """Pretty-print the selection result."""
    rec = result["recommendation"]
    alts = result["alternatives"]
    rejs = result["rejected"]
    smry = result["summary"]

    print("=" * 60)
    print("  CARRIER SELECTION — RESULTADO")
    print("=" * 60)

    if rec:
        c = rec["carrier"]
        print(f"\n✅ RECOMENDACIÓN: {c['name']} ({c['id']})")
        print(f"   Score:  {rec['score']}/100")
        print(f"   Coste:  ${rec['cost']} USD")
        print(f"   Desglose:")
        cb = rec["costBreakdown"]
        print(f"     Base:       ${cb['base']}")
        print(f"     Peso:       ${cb['weight']}")
        print(f"     Distancia:  ${cb['distance']}")
        print(f"     Subtotal:   ${round(cb['base'] + cb['weight'] + cb['distance'], 2)}")
        print(f"     Mult. ({cb['priority_multiplier']}x): ${rec['cost']}")
    else:
        print("\n❌ Sin recomendación: ningún carrier es apto.")

    if alts:
        print(f"\n📋 Alternativas ({len(alts)}):")
        for a in alts:
            print(f"   - {a['carrier']['name']:20s}  Score: {a['score']:5.1f}  Coste: ${a['cost']}")
    else:
        print("\n📋 Alternativas: ninguna.")

    if rejs:
        print(f"\n🚫 Rechazados ({len(rejs)}):")
        for r in rejs:
            print(f"   - [{r['carrierId']}] {r['reason']}")

    print(f"\n📊 Resumen:")
    print(f"   Evaluados: {smry['totalCandidates']}")
    print(f"   Aptos:     {smry['eligibleCount']}")
    print(f"   Más barato: ${smry['cheapestCost']}" if smry['cheapestCost'] else "   Más barato: N/A")
    print(f"   Más rápido: {smry['fastestDeliveryDays']} días" if smry['fastestDeliveryDays'] else "   Más rápido: N/A")
    print("=" * 60)


def _interactive_input() -> tuple[dict, dict, list[dict], dict | None]:
    """Interactive CLI mode — prompt user for data."""
    print("=== CARRIER SELECTION — Entrada manual ===\n")

    shipment = {
        "id": input("ID del envío (ej: SH-2024-8821): ").strip() or "SH-MANUAL-01",
        "sku": input("SKU del producto (ej: SHOE-BLK-42): ").strip() or "PROD-001",
        "quantity": int(input("Cantidad de unidades: ").strip() or "1"),
        "destination": {
            "city": input("Ciudad de destino: ").strip() or "Madrid",
            "country": input("País (United States / Spain): ").strip() or "Spain",
            "postalCode": input("Código postal: ").strip() or "28001",
            "distanceKm": float(input("Distancia en km: ").strip() or "350"),
        },
        "priority": input("Prioridad (Standard / Express / Same-day): ").strip() or "Express",
        "declaredValueUSD": float(input("Valor declarado USD: ").strip() or "100"),
        "carrier": None,
        "status": "Pending",
        "createdAt": "2026-12-02",
    }

    product = {
        "sku": shipment["sku"],
        "name": input("Nombre del producto: ").strip() or "Zapatillas",
        "weightKg": float(input("Peso por unidad (kg): ").strip() or "0.8"),
        "isFragile": input("¿Es frágil? (s/N): ").strip().lower() in ("s", "si", "yes", "y"),
    }

    n_carriers = int(input("\nNúmero de transportistas a evaluar: ").strip() or "3")
    carriers = []
    for i in range(n_carriers):
        print(f"\n--- Transportista {i + 1} ---")
        carriers.append({
            "id": input("  ID: ").strip() or f"CAR-{chr(65 + i)}",
            "name": input("  Nombre: ").strip() or f"Carrier {chr(65 + i)}",
            "operatesIn": [s.strip() for s in input("  Países (coma separados): ").strip().split(",") or ["Spain"]],
            "baseRateUSD": float(input("  Tarifa base (USD): ").strip() or "5.00"),
            "ratePerKgUSD": float(input("  Tarifa por kg (USD): ").strip() or "1.20"),
            "ratePerKmUSD": float(input("  Tarifa por km (USD): ").strip() or "0.05"),
            "avgDeliveryDays": int(input("  Días de entrega promedio: ").strip() or "3"),
            "onTimeRate": float(input("  Tasa de puntualidad (0-100): ").strip() or "92"),
            "maxWeightKg": float(input("  Peso máximo (kg): ").strip() or "50"),
            "handlesFragile": input("  ¿Maneja frágiles? (s/N): ").strip().lower() in ("s", "si", "yes", "y"),
            "acceptsPriority": [s.strip() for s in input("  Prioridades aceptadas (coma separadas): ").strip().split(",") or ["Standard", "Express"]],
        })

    apply_constraints = input("\n¿Aplicar restricciones adicionales? (s/N): ").strip().lower() in ("s", "si", "yes", "y")
    constraints = None
    if apply_constraints:
        constraints = {
            "minScore": float(input("  Score mínimo (default 50): ").strip() or "50"),
            "maxCostUSD": float(input("  Coste máximo USD (dejar vacío si no): ").strip()) if input("  ¿Coste máximo? (s/N): ").strip().lower() in ("s", "si", "yes", "y") else None,
            "excludedCarrierIds": [s.strip() for s in input("  IDs a excluir (coma separados): ").strip().split(",")] if input("  ¿Excluir alguno? (s/N): ").strip().lower() in ("s", "si", "yes", "y") else [],
            "requiredOnTimeRate": float(input("  Puntualidad mínima (0-100, dejar vacío si no): ").strip()) if input("  ¿Puntualidad mínima? (s/N): ").strip().lower() in ("s", "si", "yes", "y") else None,
        }
        # Clean up empty values
        constraints = {k: v for k, v in constraints.items() if v not in (None, [], "")}
        if not constraints:
            constraints = None

    return shipment, product, carriers, constraints


def main() -> None:
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
        return

    # Detect if stdin has data (pipe / redirect)
    if not sys.stdin.isatty():
        try:
            data = json.loads(sys.stdin.read())
            result = select_carrier(
                data["shipment"],
                data["product"],
                data["carriers"],
                data.get("constraints"),
            )
            print(json.dumps(result, indent=2, default=str))
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error parsing input: {e}", file=sys.stderr)
            print("Expected JSON with keys: shipment, product, carriers", file=sys.stderr)
            sys.exit(1)
    else:
        shipment, product, carriers, constraints = _interactive_input()
        result = select_carrier(shipment, product, carriers, constraints)
        _print_result(result)

        # Optionally print JSON
        if input("\n¿Mostrar JSON completo? (s/N): ").strip().lower() in ("s", "si", "yes", "y"):
            print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()