# Instructions for AI coding and research agents

## Project objective

Maintain a trustworthy, low-maintenance research repository on the Indonesian coconut sector, centred on copra economics and downstream products. Do not redirect the project into a fresh-coconut distribution business.

## Non-negotiable evidence policy

1. Distinguish `VERIFIED`, `ESTIMATE`, `ASSUMPTION`, and `SIMULATION`.
2. Attach source URL, publication date, observation date/period, geography, unit, and product definition to every quantitative claim.
3. Prefer official and primary sources: BPS, Kementerian Pertanian, Bank Indonesia, BMKG, FAOSTAT, UN Comtrade/WITS, customs/statistical agencies, and recognized industry bodies such as ICC.
4. Use industry sources for market quotations and technical process context; state their scope and limitations.
5. Do not fabricate prices, buyers, supplier names, conversion yields, production capacity, or Kelapaku actual results.
6. Never convert an international benchmark into a Bali farm-gate price without a transparent basis and freight/tax/quality adjustments.
7. Do not combine different HS definitions or physical product bases.
8. If sources disagree, preserve both observations and explain why they may differ.
9. Do not treat analyst opinions or forecasts as facts. Include date and scenario.
10. Keep any personal or private business information out of public-facing files unless explicitly approved.

## Research workflow

- Start from the relevant research question in `docs/09-research-backlog.md`.
- Search primary sources first, then use industry sources to fill gaps.
- Record source details in `docs/10-sources.md` and structured rows in `data/raw/`.
- Update analysis only after recording the raw observation.
- Keep raw source observations immutable; append a correction row or document a revision rather than silently overwriting history.
- Include a short `What changed` section when updating market views.

## Copra economics requirements

For every batch model, separate:
- raw material acquisition cost;
- cracking/dehusking and kernel preparation;
- drying energy/fuel and labour;
- moisture and saleable yield;
- rejection, contamination, and quality discounts;
- packaging, handling, storage, and transport;
- financing/working-capital cost;
- by-product revenue;
- overhead allocation.

Report at minimum: saleable copra kg, total product revenue, direct cost, fully loaded cost, operating result per batch, cost per saleable kg, realised selling price/kg, break-even copra price/kg, and cash collection days when available.

## Code quality

- Use Python standard library unless there is a compelling reason otherwise.
- Add type hints, input validation, clear error messages, and unit tests.
- Do not put personal credentials, tokens, `.env` files, or private customer data in Git.
- Keep example figures explicitly labelled as simulations.

## Scope control

The project is designed to be sustainable with limited maintainer time. Prefer a monthly evidence update over a complex daily dashboard. Do not add automated scrapers, paid APIs, expensive infrastructure, or a factory feasibility module until the maintainer requests it.
