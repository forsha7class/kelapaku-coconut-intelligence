#!/usr/bin/env python3
"""Build the static landing page from the public research data. Standard library only."""

from __future__ import annotations

import csv
import datetime as dt
import html
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from models.copra_unit_economics import (  # noqa: E402
    BatchInput,
    aggregate_batches,
    default_scenarios,
    load_batches,
    run_sensitivity,
)

SITE = ROOT / "site"
DOCS = ROOT / "docs"
BUILT_DATE = dt.date.today().isoformat()
COLOURS = ["ember", "ochre", "leaf", "clay", "sand", "ink"]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def esc(value: Any) -> str:
    return html.escape(str(value))


def fmt_num(value: float, digits: int = 0) -> str:
    return f"{value:,.{digits}f}".replace(",", ".")


def fmt_days(days: int | None) -> str:
    return "–" if days is None else f"{days} hari"


def collect() -> dict[str, Any]:
    prices = read_csv(ROOT / "data/raw/copra_price_observations.csv")
    destinations = read_csv(ROOT / "data/raw/copra_export_destinations_2024.csv")
    indicators = read_csv(ROOT / "data/raw/sector_indicators.csv")
    taxonomy = read_csv(ROOT / "data/raw/product_taxonomy.csv")

    price_points = []
    for row in prices:
        price_points.append(
            {
                "date": row["observation_date"],
                "label": dt.date.fromisoformat(row["observation_date"]).strftime("%-d %b"),
                "value": float(row["value"]),
                "basis": row["price_basis"].upper(),
                "source": row["source_name"],
                "url": row["source_url"],
                "note": row["notes"],
            }
        )

    dest_total_kg = sum(float(row["quantity_kg"]) for row in destinations)
    dest = []
    for row in sorted(destinations, key=lambda r: -float(r["quantity_kg"])):
        share = float(row["quantity_kg"]) / dest_total_kg * 100
        dest.append(
            {
                "partner": row["partner"],
                "tonnes": float(row["quantity_kg"]) / 1000,
                "value_usd": float(row["trade_value_usd"]),
                "share": round(share, 2),
            }
        )

    single = load_batches(ROOT / "examples/sample_batch.json")[0]
    monthly = load_batches(ROOT / "examples/sample_monthly_batches.json")
    return {
        "prices": price_points,
        "destinations": dest,
        "dest_total_kg": dest_total_kg,
        "indicators": indicators,
        "taxonomy": taxonomy,
        "batch": single,
        "sensitivity": run_sensitivity(single, default_scenarios(single)),
        "monthly": aggregate_batches(monthly, as_of=dt.date(2026, 12, 31)),
        "monthly_batches": monthly,
    }


# --- charts -------------------------------------------------------------------------


def price_chart(points: list[dict[str, Any]]) -> str:
    width, height = 640, 240
    left, right, top, bottom = 48, 120, 24, 40
    values = [p["value"] for p in points]
    low, high = min(values) - 20, max(values) + 20
    plot_w, plot_h = width - left - right, height - top - bottom
    step = plot_w / (len(points) - 1)

    def x(i: int) -> float:
        return left + i * step

    def y(v: float) -> float:
        return top + (high - v) / (high - low) * plot_h

    ticks = [800, 850, 900]
    described = ", ".join(f"{p['label']} {fmt_num(p['value'])} dolar per ton" for p in points)
    label = f"Harga acuan copra domestik Indonesia (dipakai industri), Desember 2026: {described}"
    parts = [f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" aria-label="{label}">']
    for tick in ticks:
        tick_y = f"{y(tick):.1f}"
        parts.append(
            f'<line class="grid" x1="{left}" x2="{width - right}" y1="{tick_y}" y2="{tick_y}"/>'
        )
        parts.append(
            f'<text class="axis" x="{left - 10}" y="{y(tick) + 4:.1f}"'
            f' text-anchor="end">{tick}</text>'
        )
    path = " ".join(f"{'M' if i == 0 else 'L'}{x(i):.1f} {y(v):.1f}" for i, v in enumerate(values))
    parts.append(f'<path class="line" d="{path}"/>')
    for i, point in enumerate(points):
        is_last = i == len(points) - 1
        cls = " last" if is_last else ""
        value = point["value"]
        cx, cy = f"{x(i):.1f}", f"{y(value):.1f}"
        parts.append(f'<circle class="dot{cls}" cx="{cx}" cy="{cy}" r="{4 if is_last else 3}"/>')
        parts.append(
            f'<text class="val{cls}" x="{cx}" y="{y(point["value"]) - 12:.1f}"'
            f' text-anchor="middle">{fmt_num(point["value"])}</text>'
        )
        parts.append(
            f'<text class="axis" x="{cx}" y="{height - 16}" text-anchor="middle">'
            f"{esc(point['label'])}</text>"
        )
    latest_y = f"{y(values[-1]) + 4:.1f}"
    parts.append(f'<text class="axis basis" x="{width - right + 14}" y="{latest_y}">USD/t</text>')
    parts.append("</svg>")
    return "".join(parts)


def share_bars(rows: list[dict[str, Any]], minimum: float = 4.0) -> str:
    top = rows[0]["share"]
    parts = ['<ul class="share-list">']
    for i, row in enumerate(rows):
        colour = COLOURS[i] if i < len(COLOURS) else "sand"
        width_pct = max(row["share"] / top * 100, minimum)
        parts.append(
            "<li>"
            f'<span class="share-name">{esc(row["partner"])}</span>'
            f'<span class="share-track">'
            f'<span class="share-bar {colour}" style="width:{width_pct:.2f}%"></span></span>'
            f'<span class="share-value">{fmt_num(row["tonnes"], 1)} t · {row["share"]:.1f}%</span>'
            "</li>"
        )
    parts.append("</ul>")
    return "".join(parts)


def batch_card(batch: BatchInput) -> str:
    lines = [
        ("Saleable copra", f"<span data-kg>{fmt_num(batch.saleable_copra_kg, 0)}</span> kg"),
        ("Harga jual", f"IDR <span data-price>{fmt_num(batch.copra_price_idr_per_kg)}</span>/kg"),
        ("By-product", f"IDR {fmt_num(batch.byproduct_revenue_idr)}"),
        ("Biaya penuh", f"IDR {fmt_num(batch.fully_loaded_cost_idr)}"),
        (
            "Hasil operasi",
            f'<strong data-op aria-live="polite">'
            f"IDR {fmt_num(batch.operating_result_idr)}</strong>",
        ),
        (
            "Break-even",
            f"IDR <span data-be>{fmt_num(batch.break_even_copra_price_idr_per_kg)}</span>/kg",
        ),
    ]
    rows = "".join(f"<dt>{label}</dt><dd>{value}</dd>" for label, value in lines)
    return f'<dl class="ledger">{rows}</dl>'


def sensitivity_table(rows: list[dict[str, Any]]) -> str:
    keep = [
        "raw material +10%",
        "copra price -10%",
        "saleable yield -5pp",
        "drying +10%",
        "by-product zero",
    ]
    by_name = {row["scenario"]: row for row in rows}
    rows = []
    for name in keep:
        if name not in by_name:
            continue
        delta = by_name[name]["delta_vs_base_idr"]
        rows.append(
            f'<tr><td>{esc(name)}</td><td class="num{" neg" if delta < 0 else ""}">'
            f"{fmt_signed(delta)}</td></tr>"
        )
    body = "".join(rows)
    head = '<tr><th>Skenario</th><th class="num">Δ hasil operasi</th></tr>'
    return (
        f'<div class="table-scroll"><table class="mini"><thead>{head}</thead>'
        f"<tbody>{body}</tbody></table></div>"
    )


def fmt_signed(value: float) -> str:
    sign = "−" if value < 0 else "+"
    return f"{sign}IDR {fmt_num(abs(value))}"


def monthly_table(batches: list[BatchInput]) -> str:
    head = (
        '<tr><th>Batch</th><th class="num">Saleable kg</th><th class="num">Harga IDR/kg</th>'
        '<th class="num">Hasil operasi</th><th class="num">Tempo bayar</th></tr>'
    )
    rows = []
    for b in batches:
        rows.append(
            f'<tr><td>{esc(b.batch_id)}</td><td class="num">{fmt_num(b.saleable_copra_kg)}</td>'
            f'<td class="num">{fmt_num(b.copra_price_idr_per_kg)}</td>'
            f'<td class="num">{fmt_num(b.operating_result_idr)}</td>'
            f'<td class="num">{fmt_days(b.cash_collection_days)}</td></tr>'
        )
    body = "".join(rows)
    return (
        f'<div class="table-scroll"><table class="table"><thead>{head}</thead>'
        f"<tbody>{body}</tbody></table></div>"
    )


def taxonomy_list(rows: list[dict[str, str]]) -> str:
    groups: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        groups.setdefault(row["relationship_to_copra"], []).append(row)
    parts = ['<div class="taxonomy">']
    for group, items in groups.items():
        heading = esc(group.replace("_", " ").lower())
        parts.append(f'<article class="tax-group"><h4>{heading}</h4><ul>')
        for item in items:
            status = esc(item["verification_status"].replace("_", " ").lower())
            parts.append(f'<li>{esc(item["product"])} <span class="muted">{status}</span></li>')
        parts.append("</ul></article>")
    parts.append("</div>")
    return "".join(parts)


def indicator_rows(rows: list[dict[str, str]]) -> str:
    body = "".join(
        f'<tr><td>{esc(r["indicator"])}</td><td class="num">{esc(r["observation_period"])}</td>'
        f'<td class="num">{fmt_num(float(r["value"]), 1)} {esc(r["unit"])}</td>'
        f'<td><span class="tag">{esc(r["status"].replace("_", " ").lower())}</span></td>'
        f'<td class="src">{esc(r["source_name"])}</td></tr>'
        for r in rows
    )
    head = (
        '<tr><th>Indikator</th><th class="num">Periode</th><th class="num">Nilai</th>'
        "<th>Status</th><th>Sumber</th></tr>"
    )
    return (
        f'<div class="table-scroll"><table class="table"><thead>{head}</thead>'
        f"<tbody>{body}</tbody></table></div>"
    )


def research_index() -> str:
    items = []
    for path in sorted(DOCS.glob("*.md")):
        headings = (
            line.removeprefix("# ").strip()
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.startswith("# ")
        )
        title = next(headings, path.stem)
        items.append(
            f'<li><span class="mono">{esc(path.stem)}</span>'
            f'<span class="doc-title">{esc(title)}</span></li>'
        )
    return f'<ul class="docs-list">{"".join(items)}</ul>'


# --- page ---------------------------------------------------------------------------


def _already_built_today() -> bool:
    index = SITE / "index.html"
    if not index.exists():
        return False
    existing = index.read_text(encoding="utf-8")
    marker = existing.split("<!-- BUILT:", 1)[-1].split(" -->", 1)[0]
    return marker == BUILT_DATE


def _stats_html(data: dict[str, Any]) -> str:
    latest = data["prices"][-1]
    dest = data["destinations"]
    stats = [
        (
            "ICC acuan domestik",
            f"US${fmt_num(latest['value'])}",
            f"per ton · {latest['label']} {latest['date'][:4]}",
        ),
        ("Ekspor copra 2024", "29.740 t", "HS 120300 · WITS"),
        (
            "Tujuan terbesar",
            f"{dest[0]['partner']} {dest[0]['share']:.1f}%",
            "dari volume ekspor copra",
        ),
        ("Sektor kelapa 2025", "US$2,50 miliar", "agregat sektor · Kementan"),
    ]
    return "".join(
        f'<article class="stat"><span class="stat-label">{esc(label)}</span>'
        f'<span class="stat-value">{esc(value)}</span>'
        f'<span class="stat-note">{esc(note)}</span></article>'
        for label, value, note in stats
    )


def _sources_html(data: dict[str, Any]) -> str:
    unique_prices = {(p["source"], p["url"], p["basis"]): p for p in reversed(data["prices"])}
    return "".join(
        f'<li><a href="{esc(p["url"])}" rel="noopener">{esc(p["source"])}</a>'
        f'<span class="muted">{esc(p["basis"])} · terbaru {esc(p["date"])}</span></li>'
        for p in unique_prices.values()
    ) + "".join(
        f'<li><a href="{esc(i["source_url"])}" rel="noopener">{esc(i["source_name"])}</a>'
        f'<span class="muted">{esc(i["indicator"])}</span></li>'
        for i in data["indicators"]
    )


def _client_payload(data: dict[str, Any]) -> dict[str, Any]:
    batch = data["batch"]
    monthly = data["monthly"]
    return {
        "batch": {
            "saleable_copra_kg": batch.saleable_copra_kg,
            "copra_price_idr_per_kg": batch.copra_price_idr_per_kg,
            "byproduct_revenue_idr": batch.byproduct_revenue_idr,
            "fully_loaded_cost_idr": batch.fully_loaded_cost_idr,
        },
        "monthly": {
            "operating_result_idr": monthly["operating_result_idr"],
            "weighted_margin_pct": monthly["weighted_margin_pct"],
            "receivables_idr": monthly["receivables_idr"],
        },
        "destinations": [
            {"partner": d["partner"], "share": d["share"]} for d in data["destinations"]
        ],
    }


def _replacements(data: dict[str, Any]) -> dict[str, str]:
    latest = data["prices"][-1]
    monthly = data["monthly"]
    return {
        "BUILT_DATE": BUILT_DATE,
        "STATS": _stats_html(data),
        "PRICE_CHART": price_chart(data["prices"]),
        "LATEST_PRICE": fmt_num(latest["value"]),
        "LATEST_DATE": latest["label"],
        "SHARE_BARS": share_bars(data["destinations"]),
        "BATCH_CARD": batch_card(data["batch"]),
        "SENSITIVITY": sensitivity_table(data["sensitivity"]),
        "MONTHLY_TABLE": monthly_table(data["monthly_batches"]),
        "MONTHLY_RESULT": fmt_num(monthly["operating_result_idr"]),
        "MONTHLY_MARGIN": f"{monthly['weighted_margin_pct']:.2f}",
        "MONTHLY_RECEIVABLES": fmt_num(monthly["receivables_idr"]),
        "TAXONOMY": taxonomy_list(data["taxonomy"]),
        "INDICATORS": indicator_rows(data["indicators"]),
        "RESEARCH_INDEX": research_index(),
        "SOURCES": _sources_html(data),
        "DATA_JSON": json.dumps(_client_payload(data), ensure_ascii=False, separators=(",", ":")),
    }


def render(data: dict[str, Any]) -> str:
    """Fill the template with the research data. Raises if a token is left over."""
    page = (SITE / "template.html").read_text(encoding="utf-8")
    for key, value in _replacements(data).items():
        page = page.replace("{{" + key + "}}", value)
    leftover = page.split("{{")[1:]
    if leftover:
        raise ValueError(f"Unreplaced template token: {leftover[0].split('}}')[0]!r}")
    return page


def build(force: bool) -> Path:
    index = SITE / "index.html"
    if not force and _already_built_today():
        print("index.html already built today; use --force to rebuild.")
        return index
    page = render(collect())
    index.write_text(page, encoding="utf-8")
    print(f"Wrote {index} ({len(page)} bytes)")
    return index


if __name__ == "__main__":
    build(force="--force" in sys.argv[1:])
