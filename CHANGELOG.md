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
