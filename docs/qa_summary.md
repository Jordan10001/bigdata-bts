# QA Summary — US Flight On-Time Performance 2010–2026 (BTS)

Build date: 2026-09-29 · Source: BTS Reporting Carrier On-Time Performance (TranStats) · 17 yearly Parquet files (2010–2026). Machine-readable results: `bts_qa.json` (ships in `docs/`).

## Totals

- **Rows:** 105,022,841 across 17 yearly files (2010–2026)
- **Size:** 2,925,392,155 bytes (~2.72 GB; ~164 MB average per file)
- **Columns:** 110 in every file (unified schema)
- **Coverage:** 2010-01-01 → 2026-07-31; 2026 is partial (through July 31)
- **Rows per year:** 4,120,343 (2026, partial) – 7,422,037 (2019)
- **Cancelled flights:** 1,966,119 (~1.87% of all rows)
- **Diverted flights:** 253,160 (~0.24% of all rows)
- **Duplicate key groups:** 4 (3 in 2017, 1 in 2018 — all other years clean)

## Validation methods

Every yearly file was checked in DuckDB directly against the built Parquet:

- `COUNT(*)` — row count per file; cross-checked against build totals.
- `SUM(Cancelled)` / `SUM(Diverted)` — cancellation and diversion counts per file.
- `MIN(FlightDate)` / `MAX(FlightDate)` — coverage; every full year spans January 1 – December 31; the 2026 file spans 2026-01-01 – 2026-07-31 (partial by design).
- NULL counts on key columns (`DepTime`, `DepDelay`, `ArrDelay`, `Tail_Number`, `CancellationCode`) — used to validate structural NULL semantics.
- Duplicate check on the composite key — `GROUP BY FlightDate, Reporting_Airline, Flight_Number_Reporting_Airline, Origin, Dest, CRSDepTime HAVING COUNT(*) > 1`.
- Column-count check per file — 110 columns present in every file.
- Schema / null-rate profile on a representative file (2026) — `docs/schema.json`.

## Results — per year

| Year | Rows | Cancelled | Diverted | Size (MB) |
|---:|---:|---:|---:|---:|
| 2010 | 6,450,117 | 113,255 | 15,474 | 179.6 |
| 2011 | 6,085,281 | 115,978 | 14,399 | 170.7 |
| 2012 | 6,096,762 | 78,862 | 12,519 | 173.1 |
| 2013 | 6,369,482 | 96,012 | 14,160 | 188.0 |
| 2014 | 5,819,811 | 126,984 | 14,449 | 168.6 |
| 2015 | 5,819,079 | 89,884 | 15,187 | 167.2 |
| 2016 | 5,617,658 | 65,861 | 13,652 | 159.6 |
| 2017 | 5,674,621 | 82,693 | 12,530 | 161.8 |
| 2018 | 7,206,195 | 116,539 | 17,842 | 182.5 |
| 2019 | 7,422,037 | 134,925 | 18,880 | 180.9 |
| 2020 | 4,688,354 | 281,034 | 7,744 | 110.8 |
| 2021 | 5,995,397 | 103,060 | 14,117 | 156.3 |
| 2022 | 6,729,125 | 181,286 | 15,826 | 169.5 |
| 2023 | 6,847,899 | 87,943 | 16,552 | 170.6 |
| 2024 | 7,079,061 | 96,315 | 17,499 | 176.5 |
| 2025 | 7,001,619 | 102,876 | 19,258 | 171.7 |
| 2026 | 4,120,343 | 92,612 | 13,072 | 102.5 |
| **Total** | **105,022,841** | **1,966,119** | **253,160** | **2,789.9** |

Size (MB) = bytes ÷ 1024². The total corresponds to 2,925,392,155 bytes ≈ 2.72 GB. 2026 covers January–July only.

## Null-count profile — key columns (per year)

| Year | `DepDelay` NULL | `ArrDelay` NULL | `Tail_Number` NULL |
|---:|---:|---:|---:|
| 2010 | 108,777 | 128,729 | 34,838 |
| 2011 | 111,752 | 130,377 | 20,758 |
| 2012 | 75,723 | 91,381 | 14,979 |
| 2013 | 91,681 | 110,172 | 17,164 |
| 2014 | 122,742 | 141,433 | 16,173 |
| 2015 | 86,153 | 105,071 | 14,721 |
| 2016 | 63,456 | 79,513 | 12,892 |
| 2017 | 80,343 | 95,211 | 12,511 |
| 2018 | 113,089 | 134,731 | 14,489 |
| 2019 | 130,110 | 153,805 | 17,837 |
| 2020 | 279,899 | 288,779 | 153,946 |
| 2021 | 100,744 | 117,178 | 16,394 |
| 2022 | 177,348 | 197,113 | 34,560 |
| 2023 | 84,529 | 104,496 | 15,486 |
| 2024 | 92,970 | 113,814 | 20,152 |
| 2025 | 98,591 | 122,135 | 12,501 |
| 2026 | 89,312 | 105,684 | 13,226 |

## Findings & notes

### Structural NULLs — as expected, validated

- `ArrDelay` is NULL for cancelled and diverted flights: per-year NULL counts match `Cancelled + Diverted` **exactly in 10 of 17 years**; deviations are tiny — +1 row in 2020, 2021, 2022, 2023 and 2025; −12 in 2017; +350 in 2018 (largest, ≈0.005% of that year's rows).
- `DepDelay` / `DepTime` NULL counts sit slightly **below** each year's cancellation count (by 1,135–4,815 rows) — consistent with the small subset of cancelled flights that have gate-departure data recorded (gate-return cases; see `FirstDepTime` / `TotalAddGTime` / `LongestAddGTime`).
- `CancellationCode` is populated only for cancelled flights (2026 check: ≈2.25% non-NULL vs ≈2.25% cancelled share).
- `Tail_Number` missing values range ~12.5k–153.9k per year; 2020 spikes to 153,946 (~3.3% of that year's rows) — a COVID-era anomaly.

### Duplicate key groups — 4 across ~105M rows (kept as published)

- The duplicate check on (`FlightDate`, `Reporting_Airline`, `Flight_Number_Reporting_Airline`, `Origin`, `Dest`, `CRSDepTime`) found **4 duplicate groups**: 3 in 2017, 1 in 2018. Every other year is clean.
- **Decision: kept as published** — no rows were removed. Rationale: this is a negligible fraction of ~105M rows (~0.000004%), and dropping rows could hide genuine source-data behavior; the groups may reflect source retransmissions or unusual operational cases. Note the check covers only the six-field composite key — rows inside a group could still differ in other fields.
- Users needing strict uniqueness can de-duplicate on the composite key; the four groups can be inspected case-by-case if they matter for a specific use case.

### 2020 — COVID-19 collapse (data caveat, not a defect)

- 4,688,354 rows vs 7,422,037 in 2019 (**−36.8%**) — the lowest full year in the window.
- 281,034 cancellations (~6.0% of the year's flights) — the highest count and rate in the dataset.
- Missing tail numbers also spike (153,946; ~3.3%). Model or analyze 2020 separately.

### 2026 — partial year

- The 2026 file covers **2026-01-01 → 2026-07-31 only** (4,120,343 rows — the smallest annual total, by design). Do not compare its totals or rates directly with full years; it will be extended on the annual update cycle.
