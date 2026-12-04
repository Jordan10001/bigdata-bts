# License & Sources — US Flight On-Time Performance 2010–2026 (BTS)

_Build date: 2026-09-29 · v1.0 · 17 yearly Parquet files (2010–2026) · 105,022,841 rows_

## License of this compilation

This compilation — the 17 yearly Parquet files (2010–2026), the sample, and the documentation — is released under **CC0 1.0 Universal (Public Domain Dedication)** (SPDX: `CC0-1.0`).

> To the extent possible under law, the publishers of this compilation have waived all copyright and related or neighboring rights to this dataset.
>
> Full legal text: <https://creativecommons.org/publicdomain/zero/1.0/legalcode>

Under CC0 1.0 you can copy, modify, distribute and use the material, including for commercial purposes, without asking permission or providing attribution. The material is provided "as is", without warranties of any kind. No attribution is required by the license — but if you can, please keep the citations below so that the original data producer gets credit.

## Public-domain status of the source data

The underlying records are produced by the U.S. Department of Transportation's Bureau of Transportation Statistics (BTS), a U.S. federal agency. As works of the U.S. Government, they are not subject to copyright protection in the United States (17 U.S.C. § 105) and are in the public domain in the United States.

This Parquet compilation is an independent repackaging of U.S. Government data; it is not endorsed by DOT/BTS.

## Sources

All records were built from the **Reporting Carrier On-Time Performance (1987–present)** table of the On-Time database in the BTS TranStats data library:

| Source | Link |
|---|---|
| TranStats — BTS data library | <https://www.transtats.bts.gov/> |
| On-Time Performance table (field selector / download page) | <https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr> |
| Bulk monthly archives ("PREZIP"), one ZIP per month | `https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_<YYYY>_<M>.zip` |
| Record layout (109 named fields; shipped with each monthly archive) | `readme.html` inside each monthly ZIP |
| Lookup tables (carriers / airports / cancellation codes) | `https://www.transtats.bts.gov/Download_Lookup.asp?Lookup=L_UNIQUE_CARRIERS` · `…?Lookup=L_AIRPORT_ID` · `…?Lookup=L_CANCELLATION` |

How the files relate: each yearly Parquet file merges the twelve monthly extracts of that year (2026: January–July only, partial by design); the source archives indicate their time period in the file name. PREZIP archives are static files — the stable path for bulk downloads.

> Note (at build time): on 2026-09-28/29 TranStats displayed a database-maintenance / recovery notice, with live database-backed downloads temporarily unavailable. The static archive files remain the recommended bulk path; retry the live download pages later if you need the field selector.

## Citations

Suggested citation for this data:

> U.S. Department of Transportation, Bureau of Transportation Statistics. Airline On-Time Performance Data. https://www.transtats.bts.gov (accessed 2026-09-29).

## Attribution block (ready to paste)

```text
Flight data: U.S. Department of Transportation, Bureau of Transportation Statistics,
Airline On-Time Performance Data, https://www.transtats.bts.gov (accessed 2026-09-29).

Repackaged as "US Flight On-Time Performance 2010–2026" (Kaggle,
https://www.kaggle.com/datasets/dianatofficial/us-flight-on-time-performance-2010-2026),
released under CC0 1.0. Original records are U.S. Government works in the public domain.

This dataset is an independent repackaging; it is not endorsed by DOT/BTS.
```
