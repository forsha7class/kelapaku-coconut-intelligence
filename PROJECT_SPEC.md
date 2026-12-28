# Project specification — Kelapaku Coconut Intelligence

## Product vision

A lightweight, evidence-led GitHub repository that helps understand the Indonesian coconut sector, especially copra production economics and the products created downstream of copra processing.

## Primary users

- Kelapaku owner/operator reviewing actual copra batches.
- Research assistant or AI coding agent maintaining sector research.
- Future analyst comparing local transactions with official and international benchmarks.

## MVP requirements

### Research layer
- [x] Research charter and clear project boundaries.
- [x] Coconut-to-copra value-chain diagram.
- [x] Product taxonomy separating copra derivatives from other coconut co-products.
- [x] Market snapshot with date, geography, unit, basis, and caveats.
- [x] Source registry with evidence rules.
- [ ] Add local Bali price observations from actual supplier and buyer quotations.
- [ ] Add buyer specification records and quality-deduction rules.

### Data layer
- [x] Copra price-observation CSV.
- [x] National sector/trade indicators CSV.
- [x] Product taxonomy CSV.
- [x] Batch, buyer-quote, supplier-quote, and cash-flow templates.
- [ ] Add at least five actual batches before treating the unit-economics model as decision-grade.

### Economics layer
- [x] Single-batch copra calculator.
- [x] Direct cost, fully loaded cost, contribution, operating result, cost/kg, and break-even price.
- [x] Moisture mass-balance utility.
- [x] Unit tests.
- [x] Acceptance rate, yield ratio, moisture-normalised weight, and cash collection days.
- [x] Sensitivity scenarios for input price, copra price, yield, energy, quality, payment delay, and by-product income.
- [x] Multi-batch monthly aggregation with weighted KPIs and an `as_of` cash/receivables split.

### Downstream layer
- [x] Direct copra pathway: crude oil, cake/meal, RBD oil, oleochemicals.
- [x] Separate whole-nut co-products: shell charcoal, coir, cocopeat.
- [x] Separate fresh-kernel route: VCO and coconut milk.
- [ ] Add buyer specifications, indicative scale, and process-capital ranges for each downstream route.
- [ ] Validate copra cake/meal offtake and specifications with actual mills/feed buyers.

## Non-functional requirements

- Python standard library only for the initial model.
- No paid API, cloud server, scraper, or always-on dashboard required.
- Every quantitative claim must be attributable and dated.
- Simulations must be visually labelled.
- No confidential supplier/customer contact data in public Git history.
- A normal monthly research update should be sufficient at the current project stage.

## Acceptance criteria for the first research release

1. A new user can understand the repository purpose and boundaries from README.
2. Every market observation has a source and comparable unit/basis.
3. Copra is not conflated with whole coconut, coconut oil, or copra cake/meal.
4. The batch model runs from a JSON input and passes tests.
5. All examples are identified as simulations.
6. The next five research tasks are explicit in the backlog.
