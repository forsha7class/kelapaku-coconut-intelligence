# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Initial research pack: charter, value-chain map, market intelligence,
  copra quality/process notes, unit economics, downstream products, 2027 risk
  and resilience, data methodology, research backlog, and source registry.
- `models/copra_unit_economics.py` single-batch calculator with moisture
  mass-balance utility, break-even price, and by-product revenue handling.
- Unit tests for the calculator.
- Raw data CSVs (price observations, trade destinations, taxonomy, sector
  indicators) and operational templates (batch, buyer quote, supplier quote,
  monthly cashflow).
- Project governance files: README, AGENTS.md, PROJECT_SPEC.md,
  CONTRIBUTING.md, CODE_OF_CONDUCT.md, SECURITY.md, MIT LICENSE.
- CI: unit tests and ruff lint via GitHub Actions.

### Changed (2026-12-28 model upgrade)

- Batch model now tracks dispatched vs accepted weight (acceptance rate,
  rejected kg), kernel-to-copra yield, moisture-normalised weight, and cash
  collection days, with validation for each.
- Added sensitivity analysis covering the documented cases (raw material,
  copra price, saleable yield, drying cost, quality penalty, payment delay,
  by-product zero).
- Added multi-batch monthly aggregation with weighted KPIs and an `as_of`
  cash/receivables split; CLI accepts a list of batches.
- Added `examples/sample_monthly_batches.json` (simulation).
- Test suite expanded from 5 to 21 tests.

### Data correction and third review (2026-12-28)

- Corrected the ICC copra series against the source PDFs. Rows for 12 Dec (840)
  and 19 Dec (829) could not be found in any ICC bulletin; the 829.16 figure on
  the ICC website chart is labelled *Copra (Philippines Domestic)*. Both rows
  were removed. The October and November Indonesian quotations were added from
  the published bulletins, and the series now ends at US$874/t on 5 Dec 2026
  (the only dated column in the December bulletin).
- The site's latest-price note is computed from the data instead of a hardcoded
  date.
- Model: unknown scenario keys are rejected (a typo like `magic_delta` used to
  run silently as a no-op).
- Model: `as_of` cash and receivables use `net_revenue_idr` (after buyer
  deductions) instead of gross revenue.
- Test suite expanded from 44 to 46 tests.

### Engine extensions (2026-12-28)

- Model: buyer `deductions_idr` with `net_received_idr` in the report.
- Model: `dry_basis(price_basis=...)` restates a batch at the target moisture,
  either keeping copra revenue constant or keeping the quoted price.
- Model: `cost_drivers()` (share of fully loaded cost) and
  `cost_per_kg_breakdown()`.
- Model: monthly aggregation includes a `batches` list with each batch's
  result, margin and collection days.
- Site generator: `build()` split into `_stats_html`, `_sources_html`,
  `_client_payload`, `_replacements` and a testable `render()`; the rebuilt page
  is byte-identical to the previous output.
- Test suite expanded from 36 to 44 tests.

### Accessibility and data checks (2026-12-28)

- All text now clears 4.5:1 contrast (muted ink `#665e51`, simulation label
  `#6b4f1a` on its wash); the lowest pair measures 5.62:1.
- Added a skip link, a visible focus ring on the range inputs, and an
  `aria-live` announcement for the operating result.
- Nav primary button no longer inherits the link size or colour.
- Source list groups each source once with its latest observation date.
- Chart labels every point with one decimal and no longer relies on colour.
- Added `scripts/check_data.py`, which validates the raw CSVs against the
  evidence rules (required columns, source URL, ISO dates, numeric values,
  allowed status, duplicates). Wired into CI and `make data`.
- Added `tests/test_check_data.py`; suite is now 36 tests.

### Fixed and hardened (2026-12-28 second review)

- Reject non-finite numbers (`NaN`, `Infinity`) in batch inputs and costs.
- Reject unknown `costs_idr` keys, so a typo like `raw_matrial` fails loudly
  instead of quietly becoming zero cost.
- `saleable yield -Npp` scenarios now remove real yield points when
  `kernel_input_kg` is known (`yield_delta_pp`), instead of cutting weight by
  a percentage.
- Monthly aggregation no longer divides by zero when every dated batch has
  zero revenue; collection days are reported as unknown.
- `aggregate_batches` rejects duplicate `batch_id` values.
- `--as-of` now also works for a single batch (`single_report`).
- Added `docs/11-design-analysis.md`, a measured design analysis of the
  landing page (tokens in px/hex plus taste principles).
- Sources list de-duplicates repeated links; range inputs get a visible focus ring.
- Test suite expanded from 21 to 29 tests.

### Added (2026-12-28 landing page)

- `site/` landing page and dashboard built from the research data:
  dated ICC price chart, 2024 export destinations, interactive batch
  calculator, monthly summary, product map, research index, and sources.
- `scripts/build_site.py` generator (standard library only) and
  `site/template.html`.
- `.github/workflows/pages.yml` to test, build, and deploy to GitHub Pages.
- `make site` target.
