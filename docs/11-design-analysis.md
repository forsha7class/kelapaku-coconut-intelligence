# kelapaku-coconut-intelligence.github.io design analysis

Status: self-analysis. The live page was rendered at 1440×900 in Chromium and its DOM was
measured with a real browser. This is not a third-party site, so the analysis judges the
page against its own stated direction.

## Design Map

### Colour
- Paper `#f4f0e8`, raised surface `#fbf9f4`, second surface `#efe9dd`.
- Ink `#1e1b16`, secondary `#5c5447`, muted `#8a8172`.
- Hairlines `#ddd3c1` (structural) and `#e8e0d1` (inside cards).
- Accent `#3f5d43`, accent ink `#2c4530`, accent wash `#e3e9dd`.
- Series colours for the export bars: `#a4552f`, `#b0852e`, `#5f7d4e`, `#8d6a52`, `#b9ab90`.
- Semantic only: `#8a3b2b` for a negative result, accent for a positive one.
- One warm neutral ramp, three text roles, one accent. No hue gradients, no glows.

### Typography
- Interface: Inter (system fallback stack), 400 and 500 only.
- Display: Iowan Old Style / Palatino / Georgia serif, 400, used for h1 (clamp 36–56px),
  h2 (30px) and the big figures.
- Figures and meta: system mono at 11, 12, 12.5 and 13px.
- Scale in use: 11, 12, 12.5, 13, 14, 15, 16, 18, 30, 36–56. Weights stay at 400–500.
- Tabular numerals globally for prices and weights.

### Spacing and layout
- 4px grid; container max width 1120px, 32px page edges.
- Top bar 60px; sections 64px vertical padding; panel padding 20–22px.
- Grids: hero stats 4 columns, market panels 1.35fr/1fr, calculator 1.4fr/1fr,
  monthly summary 3 columns. All collapse to one column at 860px.

### Shape and depth
- Radii: 4 (tags), 6 (small controls), 10 (buttons), 14 (panels and cards), 999 (basis tags).
- Nested radius holds: panel 14 with 20px padding, inner cards 10.
- Depth comes from one hairline plus a surface step. No coloured shadows.

### Controls
- Nav links and buttons render at 44px height (touch target).
- Range sliders are the only inputs; each has a visible label and an output value.

## Taste DNA

### 1. Dates and bases over adjectives
- **Trigger:** every number on the page comes from a dated observation of a commodity.
- **Decision:** prices carry their basis in mono (`INDUSTRY USE · USD/ton`), and stats carry a
  date or period under the figure, rather than words like "current".
- **Reason:** a copra price is meaningless without its basis; the reader has to know whether it
  is farm-gate, mill-gate or an industry quotation before comparing anything.
- **Evidence:** the ICC panel's basis tag and caveat, the `19 Des 2026` stat note, the
  `HS 120300` tag on the export panel.

### 2. Restraint: one accent, coloured only where it means something
- **Trigger:** a data-heavy page that could easily become a rainbow dashboard.
- **Decision:** the chrome stays in warm neutrals; the accent appears only on the price line,
  the primary button, the last data point and the brand mark. Series hues are confined to the
  export bars.
- **Reason:** with one accent, the single line on the chart reads instantly as the thing to look at.
- **Evidence:** the chart uses accent for the whole series; the stat cards have no colour at all.

### 3. Serif for statements, sans and mono for numbers
- **Trigger:** a research page that must read like a working paper, not a SaaS landing page.
- **Decision:** headings and hero figures are in a book serif; body is Inter; every number,
  tag and date is mono with tabular figures.
- **Reason:** the serif gives the page a document voice while the mono keeps columns of
  figures aligned and comparable.
- **Evidence:** `29.740 t` and `US$829` set in serif, the sensitivity deltas
  (`−IDR 120.000`) in mono.

### 4. Simulation is labelled, never mistaken for fact
- **Trigger:** the calculator and the monthly summary show plausible but invented batch data.
- **Decision:** the batch card carries a `SIMULASI` tag and the monthly panel repeats
  "bukan hasil Kelapaku".
- **Reason:** an unlabelled plausible number is the fastest way to turn a research tool into
  misinformation.
- **Evidence:** the ochre `SIMULASI` label and the caveat under the monthly table.

## Friction found in this pass

- The desktop chart shows a `USD/t` note beside the last point but no y-axis title; the tick
  labels alone have to imply the unit.
- The `Menu` button renders at 0×0 on desktop (hidden by design) but stays in the tab order
  before it is displayable, so keyboard users can reach an invisible control.
- Sources repeat the same link for each observation row (three ICC rows share one URL), which
  reads as noise in the list.
