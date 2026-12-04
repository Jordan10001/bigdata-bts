# Data Dictionary — US Flight On-Time Performance 2010–2026 (BTS)

**Dataset:** US Flight On-Time Performance 2010–2026 (`us-flight-on-time-performance-2010-2026`) — an analysis-ready Parquet repackaging of the U.S. DOT/BTS Reporting Carrier On-Time Performance data.
**Source:** U.S. Department of Transportation, Bureau of Transportation Statistics (TranStats) — <https://www.transtats.bts.gov>
**Files:** 17 annual Parquet files (`bts_2010.parquet` … `bts_2026.parquet`) · **Rows:** 105,022,841 · **Columns:** 110 · **Coverage:** 2010-01-01 → 2026-07-31 (2026 is a partial year) · **Built:** 2026-09-29

One row per scheduled flight record. Columns **1–109 correspond, in order, to the official BTS record layout**; column 110 is a trailing artifact of the source records (see Reading notes). Types and NULL rates in this document were profiled with DuckDB on the representative file `bts_2026.parquet` (machine-readable copy: `docs/schema.json`).

## Units & conventions

| Aspect | Convention |
|---|---|
| Clock times | Local time at the applicable airport, `hhmm` format (e.g., `0856` = 08:56), as published. Applies to `CRSDepTime`, `DepTime`, `WheelsOff`, `WheelsOn`, `CRSArrTime`, `ArrTime`, and the `Div*WheelsOn` / `Div*WheelsOff` fields. Stored as text (`VARCHAR`). |
| Delays | Minutes. `DepDelay` / `ArrDelay` may be negative (early); the `*Minutes` variants clamp early values to 0. |
| Durations (explicitly stated in the BTS layout) | Minutes: `TaxiOut`, `TaxiIn`, `CRSElapsedTime`, `ActualElapsedTime`, `AirTime`, `DivActualElapsedTime`, and all delay fields. |
| Ground-time fields | `TotalAddGTime`, `LongestAddGTime`, `Div*TotalGTime`, `Div*LongestGTime` are time values of the same family as the minute-based durations above. |
| Distance | Miles (`Distance`, `DivDistance`); `DistanceGroup` = 250-mile intervals. |
| Delay groups | `DepartureDelayGroups` / `ArrivalDelayGroups` — 15-minute intervals. |
| Indicators | 1 = yes, 0 = no; stored as floating point (`DOUBLE`) in this build. |
| Timezone | Not provided anywhere in the dataset — every clock time is a local time. |

## Reading notes

### NULL patterns — cancelled & diverted records

- **Cancelled records** (`Cancelled = 1`): the flight did not operate, so actual-operation fields (actual times, taxi, elapsed/air time, delays) have no values (NULL). `CancellationCode` is populated only for cancelled flights (≈2.25% of rows in the representative 2026 file — matching the cancellation share). A small number of cancelled flights had left the gate and returned: the gate-return fields `FirstDepTime`, `TotalAddGTime`, `LongestAddGTime` cover “Gate Return or Cancelled Flight” cases, which is why some departure-related null counts fall slightly below the cancellation counts in `qa_summary.md`.
- **Diverted records** (`Diverted = 1`): `ArrDelay` and `ActualElapsedTime` remain NULL for all diverted flights (per the BTS record layout); their diverted-flight equivalents are `DivArrDelay` and `DivActualElapsedTime`. The `Div1*`–`Div5*` blocks record each diverted landing; `DivReachedDest` indicates whether the flight ultimately reached its scheduled destination.
- Observed NULL counts per year for key columns are tabulated in `qa_summary.md`.

### Schema, years & harmonization

- **One unified schema:** all 17 annual files carry the the same 110 columns in every file (column count verified per file; order follows the shared BTS layout), so queries across 2010–2026 need no schema alignment.
- **Column availability varies slightly by year at the source;** the harmonized schema keeps all 110 columns for every year and leaves values that were not reported as NULL, rather than branching the schema by year.
- **Representative profiling:** types and NULL rates above come from `bts_2026.parquet`; NULL behavior can vary year to year.
- **Trailing artifact:** column #110 (`column109`) has no counterpart in the BTS record layout (which defines 109 named fields) and is 100% NULL — it is retained only so every file has the same width (safe to ignore or drop).
- **Loader typing:** columns with no values in the representative file (most `Div3*`–`Div5*` fields) were typed `VARCHAR` by the loader; sparse fields (`Div1*`, `Div2*`, gate-return fields) are defined for all years but populated only when applicable.

Column groups below are thematic; the `#` column gives each column's position in the file schema. **Unless a row's Notes state otherwise, the column has no missing values** in the representative profile.

---

## 1 · Time & Date — columns 1–6

Calendar fields, repeated on every record.

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 1 | `Year` | BIGINT | Flight year. | — |
| 2 | `Quarter` | BIGINT | Quarter of the year (1–4). | — |
| 3 | `Month` | BIGINT | Calendar month. | — |
| 4 | `DayofMonth` | BIGINT | Day of month. | — |
| 5 | `DayOfWeek` | BIGINT | Day of week. | — |
| 6 | `FlightDate` | DATE | Flight date (yyyymmdd in the source records). | Stored as DATE; duplicate-check key component. |

## 2 · Carrier & Flight — columns 7–11

Who operated the flight and under which flight number.

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 7 | `Reporting_Airline` | VARCHAR | Unique carrier code. When the same code has been used by multiple carriers, a numeric suffix is used for earlier users (e.g., `PA`, `PA(1)`, `PA(2)`); use this field for analysis across a range of years. | Duplicate-check key component. |
| 8 | `DOT_ID_Reporting_Airline` | BIGINT | Airline (carrier) identification number assigned by US DOT — a unique carrier holds and reports under the same DOT certificate regardless of code, name, or holding company. | Stable numeric identity for joins. |
| 9 | `IATA_CODE_Reporting_Airline` | VARCHAR | Carrier code assigned by IATA. | May not be unique over time (codes can be reassigned); prefer `Reporting_Airline` for analysis. |
| 10 | `Tail_Number` | VARCHAR | Aircraft tail number. | Nullable — ~0.32% NULL in the representative file; varies by year (~0.2%–3.3%, see `qa_summary.md`). |
| 11 | `Flight_Number_Reporting_Airline` | BIGINT | Flight number. | Numeric in this build; duplicate-check key component. |

## 3 · Origin Airport — columns 12–20

Identifiers and geography of the departure airport.

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 12 | `OriginAirportID` | BIGINT | Origin airport ID. An identification number assigned by US DOT to identify a unique airport. | Use for airport analysis across a range of years — airport codes can change and be reused. |
| 13 | `OriginAirportSeqID` | BIGINT | Origin airport sequence ID — identifies a unique airport at a given point in time. | Airport attributes (name, coordinates) may change over time. |
| 14 | `OriginCityMarketID` | BIGINT | Origin city market ID. | Consolidates airports serving the same city market. |
| 15 | `Origin` | VARCHAR | Origin airport (code). | e.g., `LGA`; duplicate-check key component. |
| 16 | `OriginCityName` | VARCHAR | Origin city name. | e.g., “New York, NY”. |
| 17 | `OriginState` | VARCHAR | Origin state code. | — |
| 18 | `OriginStateFips` | VARCHAR | Origin state FIPS code. | Stored as text (`VARCHAR`). |
| 19 | `OriginStateName` | VARCHAR | Origin state name. | — |
| 20 | `OriginWac` | BIGINT | Origin world area code. | — |

## 4 · Destination Airport — columns 21–29

Identifiers and geography of the scheduled arrival airport.

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 21 | `DestAirportID` | BIGINT | Destination airport ID. An identification number assigned by US DOT to identify a unique airport. | Use for airport analysis across a range of years — airport codes can change and be reused. |
| 22 | `DestAirportSeqID` | BIGINT | Destination airport sequence ID — identifies a unique airport at a given point in time. | Airport attributes (name, coordinates) may change over time. |
| 23 | `DestCityMarketID` | BIGINT | Destination city market ID. | Consolidates airports serving the same city market. |
| 24 | `Dest` | VARCHAR | Destination airport (code). | e.g., `OMA`; duplicate-check key component. |
| 25 | `DestCityName` | VARCHAR | Destination city name. | e.g., “Omaha, NE”. |
| 26 | `DestState` | VARCHAR | Destination state code. | — |
| 27 | `DestStateFips` | VARCHAR | Destination state FIPS code. | Stored as text (`VARCHAR`). |
| 28 | `DestStateName` | VARCHAR | Destination state name. | — |
| 29 | `DestWac` | BIGINT | Destination world area code. | — |

## 5 · Departure — columns 30–36

Scheduled vs. actual departure, and departure-delay measures.

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 30 | `CRSDepTime` | VARCHAR | CRS (scheduled) departure time — local time, `hhmm`. | Text-typed; duplicate-check key component. |
| 31 | `DepTime` | VARCHAR | Actual departure time — local time, `hhmm`. | Nullable (≈2.2%); not recorded when there is no actual departure (predominantly cancellations). |
| 32 | `DepDelay` | DOUBLE | Difference in minutes between scheduled and actual departure; early departures show negative numbers. | Minutes; may be negative. |
| 33 | `DepDelayMinutes` | DOUBLE | Same difference in minutes, with early departures set to 0. | Minutes; never negative. |
| 34 | `DepDel15` | DOUBLE | Departure delay indicator, 15 minutes or more (1 = yes). | 0/1 float; NULL when `DepDelay` is NULL. |
| 35 | `DepartureDelayGroups` | BIGINT | Departure delay intervals — 15-minute buckets. | NULL when `DepDelay` is NULL. |
| 36 | `DepTimeBlk` | VARCHAR | CRS departure time block (hourly intervals). | — |

## 6 · Arrival — columns 41–47

Scheduled vs. actual arrival, and arrival-delay measures.

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 41 | `CRSArrTime` | VARCHAR | CRS (scheduled) arrival time — local time, `hhmm`. | Text-typed. |
| 42 | `ArrTime` | VARCHAR | Actual arrival time — local time, `hhmm`. | Nullable (≈2.3%). |
| 43 | `ArrDelay` | DOUBLE | Difference in minutes between scheduled and actual arrival; early arrivals show negative numbers. | Minutes; may be negative; NULL for cancelled and diverted flights. |
| 44 | `ArrDelayMinutes` | DOUBLE | Same difference in minutes, with early arrivals set to 0. | Minutes; never negative. |
| 45 | `ArrDel15` | DOUBLE | Arrival delay indicator, 15 minutes or more (1 = yes). | 0/1 float; NULL when `ArrDelay` is NULL. |
| 46 | `ArrivalDelayGroups` | BIGINT | Arrival delay intervals — 15-minute buckets. | NULL when `ArrDelay` is NULL. |
| 47 | `ArrTimeBlk` | VARCHAR | CRS arrival time block (hourly intervals). | — |

## 7 · Taxi & Duration — columns 37–40, 51–53

Taxi, wheels and elapsed-time measures.

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 37 | `TaxiOut` | DOUBLE | Taxi out time, in minutes. | Minutes; nullable (~2.2%). |
| 38 | `WheelsOff` | VARCHAR | Wheels-off time — local time, `hhmm`. | Text-typed; nullable (~2.2%). |
| 39 | `WheelsOn` | VARCHAR | Wheels-on time — local time, `hhmm`. | Text-typed; nullable (~2.3%). |
| 40 | `TaxiIn` | DOUBLE | Taxi in time, in minutes. | Minutes; nullable (~2.3%). |
| 51 | `CRSElapsedTime` | DOUBLE | CRS elapsed time of flight, in minutes. | Minutes; essentially no missing values (2 rows in the representative file). |
| 52 | `ActualElapsedTime` | DOUBLE | Elapsed time of flight, in minutes. | Minutes; **remains NULL for all diverted flights** — use `DivActualElapsedTime`. |
| 53 | `AirTime` | DOUBLE | Flight time, in minutes. | Minutes; nullable (~2.6%). |

## 8 · Cancellation — columns 48–49

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 48 | `Cancelled` | DOUBLE | Cancelled flight indicator (1 = yes). | 0/1 float. |
| 49 | `CancellationCode` | VARCHAR | Specifies the reason for cancellation. | Non-NULL only for cancelled flights (≈2.25% of rows in the representative file); single-letter codes — decode with the BTS `L_CANCELLATION` lookup table. |

## 9 · Diversion — columns 50 & 65–109

Populated when `Diverted = 1`. The `Div1*`–`Div5*` blocks describe successive diverted airports (up to five); each block lists, for that diversion stop, the airport, wheels-on/off times, ground times, and tail number.

### 9.1 Core diversion fields

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 50 | `Diverted` | DOUBLE | Diverted flight indicator (1 = yes). | 0/1 float. |
| 65 | `DivAirportLandings` | BIGINT | Number of diverted airport landings. | Essentially no missing values. |
| 66 | `DivReachedDest` | DOUBLE | Diverted flight reaching scheduled destination indicator (1 = yes). | Populated only for diverted flights. |
| 67 | `DivActualElapsedTime` | DOUBLE | Elapsed time of a diverted flight reaching its scheduled destination, in minutes. (The `ActualElapsedTime` column remains NULL for all diverted flights.) | Minutes; substitute for `ActualElapsedTime` on diverted flights. |
| 68 | `DivArrDelay` | DOUBLE | Difference in minutes between scheduled and actual arrival for a diverted flight reaching its scheduled destination. (The `ArrDelay` column remains NULL for all diverted flights.) | Minutes; substitute for `ArrDelay` on diverted flights. |
| 69 | `DivDistance` | DOUBLE | Distance between scheduled destination and final diverted airport, in miles. Value is 0 for a diverted flight that reached its scheduled destination. | Miles. |

### 9.2 `Div1*` block — first diverted airport

(populated when the flight had at least one diverted landing)

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 70 | `Div1Airport` | VARCHAR | Diverted airport code 1. | — |
| 71 | `Div1AirportID` | BIGINT | Airport ID of diverted airport 1. Airport ID is a unique key for an airport. | — |
| 72 | `Div1AirportSeqID` | BIGINT | Airport sequence ID of diverted airport 1. Unique key for time-specific information for an airport. | — |
| 73 | `Div1WheelsOn` | VARCHAR | Wheels-on time (local time: `hhmm`) at diverted airport 1. | Text-typed. |
| 74 | `Div1TotalGTime` | DOUBLE | Total ground time away from gate at diverted airport 1. | — |
| 75 | `Div1LongestGTime` | DOUBLE | Longest ground time away from gate at diverted airport 1. | — |
| 76 | `Div1WheelsOff` | VARCHAR | Wheels-off time (local time: `hhmm`) at diverted airport 1. | Text-typed. |
| 77 | `Div1TailNum` | VARCHAR | Aircraft tail number for diverted airport 1. | — |

### 9.3 `Div2*` block — second diverted airport

(populated only for flights with ≥ 2 diverted landings — rare)

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 78 | `Div2Airport` | VARCHAR | Diverted airport code 2. | — |
| 79 | `Div2AirportID` | BIGINT | Airport ID of diverted airport 2. Airport ID is a unique key for an airport. | — |
| 80 | `Div2AirportSeqID` | BIGINT | Airport sequence ID of diverted airport 2. Unique key for time-specific information for an airport. | — |
| 81 | `Div2WheelsOn` | VARCHAR | Wheels-on time (local time: `hhmm`) at diverted airport 2. | Text-typed. |
| 82 | `Div2TotalGTime` | DOUBLE | Total ground time away from gate at diverted airport 2. | — |
| 83 | `Div2LongestGTime` | DOUBLE | Longest ground time away from gate at diverted airport 2. | — |
| 84 | `Div2WheelsOff` | VARCHAR | Wheels-off time (local time: `hhmm`) at diverted airport 2. | Text-typed. |
| 85 | `Div2TailNum` | VARCHAR | Aircraft tail number for diverted airport 2. | — |

### 9.4 `Div3*`–`Div5*` blocks — third to fifth diverted airports

(retained for schema completeness; effectively all NULL in the representative 2026 file)

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 86 | `Div3Airport` | VARCHAR | Diverted airport code 3. | — |
| 87 | `Div3AirportID` | VARCHAR | Airport ID of diverted airport 3. Airport ID is a unique key for an airport. | Loader-typed `VARCHAR` (effectively no values). |
| 88 | `Div3AirportSeqID` | VARCHAR | Airport sequence ID of diverted airport 3. Unique key for time-specific information for an airport. | Loader-typed `VARCHAR` (effectively no values). |
| 89 | `Div3WheelsOn` | VARCHAR | Wheels-on time (local time: `hhmm`) at diverted airport 3. | — |
| 90 | `Div3TotalGTime` | VARCHAR | Total ground time away from gate at diverted airport 3. | Loader-typed `VARCHAR` (effectively no values). |
| 91 | `Div3LongestGTime` | VARCHAR | Longest ground time away from gate at diverted airport 3. | Loader-typed `VARCHAR` (effectively no values). |
| 92 | `Div3WheelsOff` | VARCHAR | Wheels-off time (local time: `hhmm`) at diverted airport 3. | — |
| 93 | `Div3TailNum` | VARCHAR | Aircraft tail number for diverted airport 3. | — |
| 94 | `Div4Airport` | VARCHAR | Diverted airport code 4. | — |
| 95 | `Div4AirportID` | VARCHAR | Airport ID of diverted airport 4. Airport ID is a unique key for an airport. | Loader-typed `VARCHAR` (effectively no values). |
| 96 | `Div4AirportSeqID` | VARCHAR | Airport sequence ID of diverted airport 4. Unique key for time-specific information for an airport. | Loader-typed `VARCHAR` (effectively no values). |
| 97 | `Div4WheelsOn` | VARCHAR | Wheels-on time (local time: `hhmm`) at diverted airport 4. | — |
| 98 | `Div4TotalGTime` | VARCHAR | Total ground time away from gate at diverted airport 4. | Loader-typed `VARCHAR` (effectively no values). |
| 99 | `Div4LongestGTime` | VARCHAR | Longest ground time away from gate at diverted airport 4. | Loader-typed `VARCHAR` (effectively no values). |
| 100 | `Div4WheelsOff` | VARCHAR | Wheels-off time (local time: `hhmm`) at diverted airport 4. | — |
| 101 | `Div4TailNum` | VARCHAR | Aircraft tail number for diverted airport 4. | — |
| 102 | `Div5Airport` | VARCHAR | Diverted airport code 5. | — |
| 103 | `Div5AirportID` | VARCHAR | Airport ID of diverted airport 5. Airport ID is a unique key for an airport. | Loader-typed `VARCHAR` (effectively no values). |
| 104 | `Div5AirportSeqID` | VARCHAR | Airport sequence ID of diverted airport 5. Unique key for time-specific information for an airport. | Loader-typed `VARCHAR` (effectively no values). |
| 105 | `Div5WheelsOn` | VARCHAR | Wheels-on time (local time: `hhmm`) at diverted airport 5. | — |
| 106 | `Div5TotalGTime` | VARCHAR | Total ground time away from gate at diverted airport 5. | Loader-typed `VARCHAR` (effectively no values). |
| 107 | `Div5LongestGTime` | VARCHAR | Longest ground time away from gate at diverted airport 5. | Loader-typed `VARCHAR` (effectively no values). |
| 108 | `Div5WheelsOff` | VARCHAR | Wheels-off time (local time: `hhmm`) at diverted airport 5. | — |
| 109 | `Div5TailNum` | VARCHAR | Aircraft tail number for diverted airport 5. | — |

## 10 · Delay Causes — columns 57–61

The five BTS cause categories. **Shared population rule: these fields are filled in only for flights delayed 15 minutes or more; they are NULL otherwise** (≈77.5% NULL overall in the representative file).

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 57 | `CarrierDelay` | DOUBLE | Carrier delay, in minutes. | Minutes; NULL unless the flight was delayed ≥ 15 minutes. |
| 58 | `WeatherDelay` | DOUBLE | Weather delay, in minutes. | Minutes; NULL unless the flight was delayed ≥ 15 minutes. |
| 59 | `NASDelay` | DOUBLE | National Air System delay, in minutes. | Minutes; NULL unless the flight was delayed ≥ 15 minutes. |
| 60 | `SecurityDelay` | DOUBLE | Security delay, in minutes. | Minutes; NULL unless the flight was delayed ≥ 15 minutes. |
| 61 | `LateAircraftDelay` | DOUBLE | Late aircraft delay, in minutes. | Minutes; NULL unless the flight was delayed ≥ 15 minutes. |

## 11 · Distance — columns 55–56

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 55 | `Distance` | DOUBLE | Distance between airports (miles). | Miles. |
| 56 | `DistanceGroup` | BIGINT | Distance intervals, every 250 miles, for flight segment. | — |

## 12 · Other — columns 54, 62–64, 110

| # | Name | Type | Description | Notes |
|---|---|---|---|---|
| 54 | `Flights` | DOUBLE | Number of flights. | Count field for SUM-based aggregation. |
| 62 | `FirstDepTime` | VARCHAR | First gate departure time at origin airport. | Sparse (~99.2% NULL); appears with gate returns / cancelled flights. |
| 63 | `TotalAddGTime` | DOUBLE | Total ground time away from gate for gate return or cancelled flight. | Sparse (~99.2% NULL). |
| 64 | `LongestAddGTime` | DOUBLE | Longest time away from gate for gate return or cancelled flight. | Sparse (~99.2% NULL). |
| 110 | `column109` | VARCHAR | Unnamed trailing column — no counterpart in the BTS record layout. | 100% NULL; retained so every file has the same 110-column width; safe to ignore or drop. |

---

## Related reference tables (lookups)

Useful BTS lookups for enriching this dataset (not included in the files):

- `L_UNIQUE_CARRIERS` — carrier code → carrier name (joins on `Reporting_Airline`).
- `L_AIRPORT_ID` — airport ID / code → airport description (joins on `Origin`/`Dest` and `Div*Airport`).
- `L_CANCELLATION` — cancellation code → reason text (joins on `CancellationCode`).

Available from TranStats, e.g. `https://www.transtats.bts.gov/Download_Lookup.asp?Lookup=L_CANCELLATION` — see `LICENSE_AND_SOURCES.md`.

*Built 2026-09-29 · Source: BTS Reporting Carrier On-Time Performance (1987–present) · Numbers per the dataset build report and QA files.*
