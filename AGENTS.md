# Repository Guidelines

## Project Goal and Structure

This project analyzes large-scale U.S. DOT/BTS flight on-time data. The main analysis notebooks are `bigdata-bts.ipynb` and `Titanic_EDA_rev.ipynb`. Full yearly Parquet files are in `data/`; smaller CSV and Parquet examples are in `samples/`. Data dictionaries, source notes, and quality documentation are in `docs/`. Use sample data for quick exploration and avoid replacing or renaming source datasets.

## Analysis Workflow

Structure analysis around these stages, documenting findings and decisions as you go:

1. **Understand and collect data:** state the business question, source, coverage, and dataset structure.
2. **Profile data quality:** inspect missing values, duplicates, invalid values, types, consistency, and completeness.
3. **Explore (EDA):** examine distributions, relationships, outliers, trends, and visualizations.
4. **Clean and preprocess:** address issues found in profiling; explain handling of missing values, duplicates, outliers, formats, and scaling.
5. **Engineer and select features:** record feature selection, derived attributes, encoding, scaling, and extraction choices.
6. **Split data:** create training, validation, and test sets. For time-based flight analysis, split chronologically to avoid leakage.
7. **Develop models:** explain algorithm choices, training, tuning, and validation approach.
8. **Evaluate models:** choose metrics that fit the objective; report relevant measures such as precision, recall, F1, or ROC-AUC alongside accuracy when appropriate.

Not every analysis needs a machine-learning model. When stages are out of scope, say so and explain why. Do not silently filter, impute, or reinterpret source records.

## Development and Notebook Style

No build system, automated test suite, formatter, or linter is configured. Run notebooks in Jupyter or VS Code, in cell order. Keep each cell focused, use descriptive names and Markdown headings, and comment on non-obvious transformations. Prefer repository-relative paths, for example `data/bts_2025.parquet`. For the full archive, use Spark or DuckDB and read only needed columns. For EDA visuals, use Matplotlib and Plotly Express; aggregate or sample in Spark before converting results to Pandas, and never convert the full flight archive to Pandas. For machine-learning work, use the Spark ML API in `pyspark.ml` so training can operate on distributed data.

## Data and Documentation

Document assumptions, date coverage, data quality findings, and known limitations. Update relevant files in `docs/` when data definitions or derived outputs change. Account for the partial 2026 data and time-based leakage when modeling, as described in `README.md`.

## Commits and Pull Requests

Git history is unavailable in this checkout, so no existing commit convention can be confirmed. Use short, imperative subjects, for example `Document flight delay analysis`. Pull requests should summarize the question, methods, findings, and affected notebooks or data. Include screenshots when visual output is central, and avoid unrelated regenerated notebook output.
