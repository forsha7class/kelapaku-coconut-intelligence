# Market intelligence — Indonesia and global benchmarks

**Baseline date:** 28 December 2026. Values below are dated observations, not live prices.

## 1. Indonesia trade baseline

| Indicator | Observation | Interpretation / limitation | Status |
|---|---:|---|---|
| Indonesia copra exports, 2024 (HS 120300) | 29,739.7 t; US$25.746m | WITS/UN Comtrade; national trade flow, not Bali supply or a current selling price | VERIFIED historical |
| 2024 copra export destinations | Bangladesh 20,442.5 t; India 8,024.6 t; smaller amounts to Pakistan, China, Thailand and others | Concentration in two destinations; partner totals should be rechecked in later releases | VERIFIED historical |
| Indonesia coconut sector export value, 2025 | US$2.500bn | Kementerian Pertanian macro-statistics table; coconut sector aggregate, not copra alone | VERIFIED as published |
| Indonesia coconut sector export value, 2026* | US$1.691bn | Marked provisional/partial in the source table; do not compare directly with full-year 2025 | PROVISIONAL |

**Critical classification warning:** Coconut-sector export totals include multiple products and processing levels. They are not copra-only revenue. HS 1513 can also combine coconut, palm-kernel, or babassu oils depending on the nomenclature detail. Use narrower national tariff lines where the source provides them.

## 2. ICC price observations — December 2026

| Observation date | Indonesian domestic copra, industry use (US$/t) | Note |
|---|---:|---|
| 3 Oct 2026 | 935 | Industry-use reference quotation |
| 10 Oct 2026 | 919 | Industry-use reference quotation |
| 17 Oct 2026 | 860 | Industry-use reference quotation |
| 24 Oct 2026 | 881 | Industry-use reference quotation |
| 31 Oct 2026 | 902 | Industry-use reference quotation |
| 7 Nov 2026 | 904 | Industry-use reference quotation |
| 14 Nov 2026 | 892 | Industry-use reference quotation |
| 21 Nov 2026 | 909 | Industry-use reference quotation |
| 28 Nov 2026 | 878 | Industry-use reference quotation |
| 5 Dec 2026 | 874 | Latest dated column in the December bulletin |

The ICC December document also lists the Philippines domestic millgate coconut oil at US$1,624/t on 19 December 2026. This is a different country and product basis; it is not a direct copra conversion price for a Bali producer.

**Do not use US$874/t as a Bali farm-gate price.** It is an Indonesian domestic industry-use quotation. A real local netback needs transport, quality, moisture, location, handling, taxes, buyer basis, and transaction evidence.

## 3. Market cycle signal

A year-end 2026 industry update from TM Duché & Sons reported weaker coconut oil and copra prices through late 2026 while freight rose. It cited a European coconut-oil benchmark of US$2,027.50/t and Shanghai–Rotterdam freight rising to US$4,869 per 40-foot container by 17 December 2026. These are international benchmarks and logistics indicators, not local buying prices.

The signal for a small copra business is not "prices must rise" or "prices must fall". It is that commodity spreads can move while logistics and working-capital costs move in a different direction. A business may face lower output prices and higher costs at the same time.

## 4. Data still required at local level

- Current Bali farm-gate or trader copra prices by quality grade.
- Buyer/mill purchase prices and exact buying basis.
- Moisture limits, foreign-matter limits, colour, smell, mould, and rejection schedule.
- Actual trucking rates from source area to buyer.
- Cash versus credit terms, weighbridge practices, shrinkage, and claims deductions.
- Local coconut supply by district and month, not just annual provincial production.

## 5. Required price-series schema

Each new row in `data/raw/copra_price_observations.csv` must contain date, product, grade/specification, geography, price, currency, unit, basis, source, source URL, status, and notes. Never append a price without recording its basis.
