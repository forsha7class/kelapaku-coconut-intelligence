# Data methodology and definitions

## Status labels

| Label | Meaning |
|---|---|
| VERIFIED | A directly published observation from a traceable source; still subject to source definition and revision |
| PROVISIONAL | Published as preliminary, estimated, year-to-date, or subject to revision |
| ESTIMATE | Analyst calculation based on explicit inputs |
| ASSUMPTION | An input chosen because no reliable observation is available |
| SIMULATION | Model output generated from assumptions; not an actual business result |

## Price basis vocabulary

- Farm-gate: price paid at the farm, before downstream logistics unless explicitly included.
- Ex-warehouse: price at seller's warehouse.
- Mill-gate / industry use: price at or for an industrial mill, often with a specific quality basis.
- Delivered: includes delivery to a named destination; check which party pays unloading and claims.
- FOB: Free on Board at named export port.
- CIF: Cost, Insurance and Freight to named destination port.

These bases are not interchangeable.

## Product and quantity definitions

- Whole coconut: raw fruit; can be reported by number of nuts or tonnes.
- Copra: dried kernel, typically traded by weight.
- Copra-equivalent: statistical conversion of coconut output to a copra basis; conversion assumptions must be disclosed.
- Copra cake: residue after mechanical oil extraction; residual oil differs by method.
- Copra meal: further-processed cake/meal; must be distinguished by process and specification.
- Coconut oil: specify crude, refined, virgin, or other grade. Do not treat all coconut-derived oils as interchangeable.

## Standard data fields

`observation_date`, `publication_date`, `country`, `province`, `district`, `product`, `grade`, `price_basis`, `value`, `currency`, `unit`, `source_name`, `source_url`, `status`, `notes`.

## Update frequency

- Monthly: market prices, buyer quotes, input costs, and local observations.
- Quarterly: trade statistics, supply and industry developments, downstream market changes.
- Annual: production, planted area, export/import totals, and strategy review.

A monthly update should take priority over a daily dashboard. Do not collect data that will not influence a decision.
