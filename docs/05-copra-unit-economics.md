# Copra unit economics

## The question

What is the realised contribution and fully loaded operating result per saleable kilogram of copra, after yield loss, quality deductions, processing, logistics, storage, and financing?

## Core formulas

```text
Copra revenue              = saleable copra kg × realised price/kg
Other product revenue      = accepted by-product kg × realised by-product price/kg
Total revenue              = copra revenue + other product revenue
Direct cost                = raw material + labour + energy + drying + handling
                             + packaging + transport + quality + other variable costs
Contribution               = total revenue − direct cost
Fully loaded cost          = direct cost + overhead allocation + finance cost
Operating result           = total revenue − fully loaded cost
Fully loaded cost/kg       = fully loaded cost / saleable copra kg
Break-even copra price/kg  = (fully loaded cost − other product revenue) / saleable copra kg
Operating margin           = operating result / total revenue
```

The model in `models/copra_unit_economics.py` applies these calculations to a single batch or aggregates several batches into a monthly view. It does not forecast market prices or infer yields from national production statistics.

Implemented features:

- acceptance rate (accepted vs dispatched weight) and rejected kg;
- copra yield from kernel input;
- moisture-normalised weight at a target moisture;
- cash collection days (sale date to payment date);
- sensitivity analysis for the cases listed below;
- monthly aggregation with weighted margin, price, cost/kg, break-even, average collection days, an `as_of` cash/receivables split, and per-batch rows;
- buyer deductions and the net received after them (`deductions_idr`, `net_received_idr`);
- a dry-basis restatement (`dry_basis(price_basis="unit_price"|"target_moisture")`) and a full moisture check with `estimated_weight_at_target_moisture`;
- cost driver shares (`cost_drivers()`) and cost per kg by key (`cost_per_kg_breakdown()`).

## CLI

```bash
# single batch
python models/copra_unit_economics.py --input examples/sample_batch.json

# single batch with the documented sensitivity scenarios
python models/copra_unit_economics.py --input examples/sample_batch.json --sensitivity

# monthly aggregation of several batches, with cash split at a date
python models/copra_unit_economics.py --input examples/sample_monthly_batches.json --as-of 2026-12-31
```

Input is a batch JSON object or a non-empty list of them (see `examples/`). Optional fields: `dispatched_copra_kg`, `kernel_input_kg`, `moisture_pct` + `target_moisture_pct`, `sale_date` + `payment_date` (ISO `YYYY-MM-DD`).

## Minimum operating dashboard

| KPI | Frequency | Why |
|---|---|---|
| Raw material cost/kg saleable copra | Per batch | Detect procurement disadvantage |
| Saleable yield (%) | Per batch | Detect process loss |
| Moisture at dispatch | Per batch | Predict acceptance and deductions |
| Rejection/downgrade (%) | Per shipment | Quantify quality leakage |
| Drying energy cost/kg | Per batch | Control process cost |
| Labour cost/kg | Per batch | Measure productivity |
| Logistics cost/kg | Per shipment | Compare delivery routes |
| Realised selling price/kg | Per shipment | Avoid using quoted price as actual price |
| Contribution/kg | Per batch | Short-run operating decision |
| Fully loaded result/batch | Monthly review | Sustainability of the business |
| Buyer payment days | Per invoice | Cash conversion and liquidity |

## Sensitivity cases to run

1. Raw material cost +5%, +10%, +15%.
2. Copra price −5%, −10%, −15%.
3. Saleable yield −2, −5, and −10 percentage points.
4. Drying cost +10% and +20%.
5. Quality downgrade / moisture penalty.
6. Buyer payment delayed by 7, 14, and 30 days.
7. By-product income set to zero (conservative case).

## Guardrails

- Keep actual data separate from simulated examples.
- Calculate economics using buyer-accepted weight, not only dispatched weight.
- Do not allocate by-product revenue twice.
- Do not call contribution "net profit" when overhead, depreciation, tax, or financing has not been included.
- A positive accounting margin does not guarantee sufficient cash if inventory and receivables rise.
