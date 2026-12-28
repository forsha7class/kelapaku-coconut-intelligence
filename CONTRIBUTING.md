# Contributing

Thanks for your interest in Kelapaku Coconut Intelligence. This is an
evidence-led research repository, so the rules below matter more than usual.

## Ground rules

1. Read `README.md`, `AGENTS.md`, and `PROJECT_SPEC.md` before changing anything.
2. Every quantitative claim needs a source: URL, publication date, observation
   period, geography, unit, currency, and product definition.
3. Label each number as `VERIFIED`, `ESTIMATE`, `ASSUMPTION`, or `SIMULATION`.
4. Never mix whole-nut tonnes with copra-equivalent tonnes, farm-gate with
   mill-gate/CIF/FOB prices, or copra with coconut oil under broad HS headings.
5. Do not commit credentials, tokens, `.env` files, or private buyer/supplier
   contact data.

## Workflow

```bash
git checkout -b feat/short-description
# make changes
make test          # unit tests
make lint          # ruff (install: pip install ruff)
git add -A
git commit -m "feat: short description"
git push -u origin feat/short-description
```

Open a pull request against `main`. Keep each PR focused on one work package
from `PROJECT_SPEC.md` or one backlog item from `docs/09-research-backlog.md`.

## Updating market data

- Append new observations to `data/raw/` CSVs; never silently overwrite rows.
- If a value is corrected, add a correction row or document the revision in
  `docs/10-sources.md`.
- Add a `What changed` section to any updated market report.

## Code style

- Python standard library only for the model (`models/`), unless justified.
- Type hints, input validation, and a unit test for every new formula.
- Formatting and lint rules live in `pyproject.toml` (ruff).

## Commit messages

Use the [Conventional Commits](https://www.conventionalcommits.org/) style:
`feat:`, `fix:`, `docs:`, `data:`, `test:`, `chore:`, `ci:`.
