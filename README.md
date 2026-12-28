# Kelapaku Coconut Intelligence

[![tests](https://github.com/forsha7class/kelapaku-coconut-intelligence/actions/workflows/tests.yml/badge.svg)](https://github.com/forsha7class/kelapaku-coconut-intelligence/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

> Research, market intelligence, commodity economics, and downstream value-chain analysis for Indonesia's coconut sector, with a primary focus on **copra**.

**Research baseline:** 28 December 2026  
**Project mode:** lightweight, evidence-led research repository  
**Primary geography:** Indonesia, with Bali as an operational reference where relevant  
**Primary product:** copra and its immediate industrial outputs

## Why this repository exists

The purpose is to understand the coconut sector as an interconnected commodity system: farm supply, raw-material preparation, copra quality, processing yields, buyers, price transmission, by-products, working capital, and downstream products. The repository is not a promotion site and does not assume that a large national export market creates an attractive small-business margin.

## Scope

### Core focus — copra

- Coconut sourcing and farm-gate procurement
- Nut-to-kernel and kernel-to-copra conversion
- Drying process, moisture, contamination, grading, and rejection
- Copra storage, transport, buyer specifications, and sales channels
- Batch-level cost, yield, contribution margin, and cash conversion
- Price discovery and sensitivity analysis

### Downstream value chain

1. Copra crushing/expelling → crude coconut oil + copra cake
2. Copra cake/meal → animal-feed ingredient (subject to feed-grade specifications)
3. Crude coconut oil → refined/bleached/deodorized (RBD) oil
4. Coconut oil derivatives → fatty acids, fatty alcohols, glycerine, soap, surfactants, and other oleochemicals
5. Other coconut co-products, tracked separately from copra derivatives:
   - Shell → charcoal / activated carbon
   - Husk → coir fibre / cocopeat
   - Fresh kernel → coconut milk / cream and VCO (different processing route; not a copra derivative)

### Explicitly out of scope for the initial operating plan

- Fresh/young coconut distribution expansion
- Building a factory or buying major production equipment
- Export execution without a verified buyer, specifications, and compliance plan
- Speculative stockpiling based solely on a price forecast

## Repository map

```text
.
├── README.md
├── AGENTS.md                # instructions for AI/coding agents
├── PROJECT_SPEC.md          # product vision, MVP, acceptance criteria
├── OPENCODE_PROMPT.md       # task brief for the OpenCode agent
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
├── CHANGELOG.md
├── LICENSE                  # MIT
├── LICENSE-NOTICE.md        # third-party data notes
├── Makefile                 # make test / lint / run
├── pyproject.toml           # project metadata + ruff config
├── .github/
│   ├── workflows/tests.yml  # CI: unit tests + lint
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
├── docs/
│   ├── 01-research-charter.md
│   ├── 02-value-chain-map.md
│   ├── 03-market-intelligence.md
│   ├── 04-copra-quality-and-process.md
│   ├── 05-copra-unit-economics.md
│   ├── 06-downstream-products.md
│   ├── 07-2027-risk-and-resilience.md
│   ├── 08-data-methodology.md
│   ├── 09-research-backlog.md
│   └── 10-sources.md
├── data/
│   ├── raw/                 # sourced observations; never overwrite silently
│   └── templates/           # operational data capture templates
├── models/
│   └── copra_unit_economics.py
├── examples/
│   └── sample_batch.json    # clearly labelled simulation, not Kelapaku actuals
└── tests/
    └── test_copra_unit_economics.py
```

## Evidence rules

Every important number must carry:

- source and URL;
- publication date and observation period;
- geography and product definition;
- unit and currency;
- status: `VERIFIED`, `ESTIMATE`, `ASSUMPTION`, or `SIMULATION`;
- notes on comparability and limitations.

**Never mix:**

- whole-nut tonnes with copra-equivalent tonnes;
- farm-gate price with mill-gate, domestic-industry, CIF, or FOB quotations;
- copra with coconut oil, palm-kernel oil, or broad HS headings that combine multiple products;
- announced/listed price with completed transaction price;
- contribution margin with net profit.

## Quick start

Requires Python 3.10+; no third-party packages are required.

```bash
make test   # python -m unittest discover -s tests -v
make run    # python models/copra_unit_economics.py --input examples/sample_batch.json
make lint   # ruff check .  (pip install ruff)
```

Copy `data/templates/copra_batch_log.csv` for each production or trading batch. Replace the simulated example with actual measured data before using model outputs for a business decision.

## Initial research baseline

- Indonesia exported about **29,739.7 tonnes of copra worth US$25.75 million in 2024** (HS 120300; WITS/UN Comtrade). This is a historical trade statistic, not a current local price.
- ICC's 19 December 2026 price update showed **US$829/tonne** for Indonesian domestic copra, industry-use reference. This is not a Bali farm-gate quote and must not be used as a direct buying price.
- FAO Feedipedia describes copra meal/cake as the residue from oil extraction and documents mechanical and solvent extraction pathways. Its illustrative conversion values are not a guaranteed yield for a local mill.
- Kelapaku's 28 December 2026 research rated copra as a commodity with thin margins and a low analyst-assessed margin score. That is a warning to validate batch economics, not a final judgement on Kelapaku's actual operation.

See [docs/03-market-intelligence.md](docs/03-market-intelligence.md), [docs/05-copra-unit-economics.md](docs/05-copra-unit-economics.md), and [docs/10-sources.md](docs/10-sources.md).

## Landing page

The public landing page lives in `site/` and is deployed to GitHub Pages by
`.github/workflows/pages.yml`. It is a dashboard built from the research data:
dated ICC price chart, 2024 export destinations, an interactive batch
calculator that mirrors the model, the monthly aggregation, the product map,
the research index, and the source list.

- `site/template.html` holds the structure and styles with `{{TOKEN}}` slots.
- `scripts/build_site.py` reads the CSVs and model examples, then fills the
  tokens (`make site`, or `python scripts/build_site.py --force`).
- The page is static HTML/CSS with a small inline script, so it works on
  GitHub Pages without any server.

**Nothing sensitive goes on the page.** It only shows what is already public in
this repository: published statistics, documented benchmarks, simulated
examples, and product categories. Never add real buyer or supplier contacts,
actual batch results, private prices, or credentials to `site/` or
`data/raw/`, because the page and the repository are both public.

## Working principle

**Measure first. Protect cash. Improve yield and quality. Add downstream complexity only when a buyer and the economics are proven.**

This repository is a research and decision-support tool, not financial, legal, export, or food-safety advice.

## Contributing

Contributions are welcome under the evidence rules above. See
[CONTRIBUTING.md](CONTRIBUTING.md) for the workflow and
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for community standards.
Security issues: see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE) © 2026 Kelapaku. Third-party data notes: [LICENSE-NOTICE.md](LICENSE-NOTICE.md).
