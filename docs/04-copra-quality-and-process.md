# Copra quality and process intelligence

## Process stages to observe

1. Mature nut sourcing and incoming inspection.
2. Dehusking and shelling.
3. Kernel splitting and preparation.
4. Drying (sun, smoke, kiln, or hybrid process).
5. Conditioning/cooling before storage.
6. Sorting and removal of mouldy, burnt, contaminated, or under-dried pieces.
7. Bagging, weighing, storage, and dispatch.

## Batch data that matters

| Variable | Why it matters | How to record |
|---|---|---|
| Raw nut count / raw kernel weight | Establishes starting basis | Count and calibrated scale |
| Fresh kernel weight | Measures preparation yield | Weigh per batch |
| Wet copra weight | Tracks drying loss | Weigh after drying |
| Moisture before/after drying | Strongly affects saleable weight and acceptance | Calibrated moisture meter and sampling method |
| Saleable copra weight | Correct denominator for unit economics | Final buyer-accepted weight |
| Rejected / downgraded weight | Direct margin leakage | Record reason and buyer deduction |
| Drying fuel / energy | Major variable cost | Quantity and actual paid cost |
| Labour hours | Labour productivity | Hours by stage |
| Storage days and loss | Quality and working-capital risk | Date in/date out and stock condition |

## Quality control principles

- Ask the buyer for a written specification before assuming a grade is acceptable.
- Record moisture measurement method, sample location, and instrument calibration.
- Separate mould, foreign matter, insect damage, smoke contamination, burnt kernel, and under-dried product as different defect codes.
- Track delivered weight and buyer-accepted weight separately.
- Keep retained samples where practical for disputed loads.
- Do not claim a universal moisture threshold: buyer contracts and destination requirements govern acceptance.

## Moisture mass-balance helper

For a sample measured on a wet basis, approximate dry-solids mass as:

`dry_solids_kg = observed_weight_kg * (1 - observed_moisture_pct / 100)`

Estimated weight at target moisture:

`target_weight_kg = dry_solids_kg / (1 - target_moisture_pct / 100)`

This is a mass-balance estimate only. It does not model physical losses, volatile loss, sampling error, or buyer deductions. Moisture percentage must be measured consistently on a wet basis.
