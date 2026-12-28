# OpenCode task — develop Kelapaku Coconut Intelligence

You are working inside the `kelapaku-coconut-intelligence` repository.

## Mission

Develop a rigorous, low-maintenance research repository about Indonesia's coconut sector, focused on copra and its downstream value chain. Do not expand the business scope into fresh/young coconut distribution.

## Before changing anything

1. Read `README.md`, `AGENTS.md`, `PROJECT_SPEC.md`, and all files in `docs/`.
2. Inspect the current model and tests.
3. Preserve the distinction between copra derivatives and whole-coconut co-products.
4. Do not change historical values without recording source, date, unit, basis, and reason.

## Work package 1 — strengthen copra intelligence

Research and add evidence for:
- Indonesian copra production, exports, trade destinations, and unit values.
- Bali/local copra supply chain and seasonal variability.
- Actual buyer quality specifications: moisture, foreign matter, mould, colour, smell, and packaging.
- Domestic buyer categories: coconut-oil mills, aggregators, exporters, and feed buyers.
- Local transaction basis: farm-gate, trader, ex-warehouse, mill-gate, delivered.

Prioritise BPS, Kementerian Pertanian, UN Comtrade/WITS, FAOSTAT, ICC, and primary buyer documentation. If a value is unavailable, state the gap. Do not invent a proxy and present it as actual.

## Work package 2 — expand downstream product map

Map:
1. Copra → crude coconut oil + copra cake.
2. Copra cake → copra meal/feed ingredient.
3. Crude coconut oil → RBD oil.
4. Coconut oil → fatty acids, fatty alcohols, glycerine, soap, surfactants, and other oleochemicals.
5. Keep shell charcoal/activated carbon, coir/cocopeat, VCO, and coconut milk in separate co-product/alternate-route categories.

For each pathway document raw material, process, output, buyer type, specification, scale/capex signal, operational risks, and evidence confidence. Do not give capex ranges unless a source supports them.

## Work package 3 — improve unit economics

Review `models/copra_unit_economics.py`. Consider adding:
- batch yield ratios;
- accepted versus dispatched weight;
- quality discounts;
- moisture-normalised weight;
- sensitivity analysis for input price, copra price, yield, energy, and rejection;
- monthly cash-conversion view.

Keep actual and simulated datasets separate. Add unit tests for every new formula. Avoid external packages unless necessary.

## Work package 4 — maintainability

- Update `docs/09-research-backlog.md` with completed and new tasks.
- Update `docs/10-sources.md` and CSV source metadata for every added fact.
- Add a `What changed` note to updated market reports.
- Keep the repo easy to maintain in a few hours per month.

## Prohibited shortcuts

- No fabricated company, buyer, supplier, price, yield, or transaction data.
- No unreferenced claims about 2027 macroeconomic conditions.
- No unlabelled financial forecasts.
- No mixing HS 120300 copra exports with whole coconut or broad HS 1513 oil categories.
- No production expansion recommendations based on national market size alone.
- No dashboard or scraper before the raw dataset has enough verified observations.

## Definition of done

Tests pass, citations and evidence labels are present, the project remains within scope, and a concise summary lists added files, verified facts, assumptions, unresolved data gaps, and next actions.
