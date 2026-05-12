# WRDS One-Day Export Runbook

Use this when you have temporary WRDS access and need to quickly discover your
licensed datasets, inspect tables, and export data for modeling.

The helper script is:

```bash
scripts/wrds_one_day_export.py
```

## 1. Confirm Dependencies

From the repo root:

```bash
python -m pip install wrds pandas pyarrow
```

Check that the script loads:

```bash
python scripts/wrds_one_day_export.py --help
```

## 2. Set Your WRDS Username

Set your WRDS username once so you do not need to pass it every command:

```bash
export WRDS_USERNAME="your_wrds_username"
```

The script will still prompt for your username if `WRDS_USERNAME` is not set.
WRDS will prompt securely for your password when it connects.

## 3. Discover Licensed Libraries

List every library your temporary WRDS account can access:

```bash
python scripts/wrds_one_day_export.py --list-libraries
```

Look for Capital IQ-related library names:

```bash
python scripts/wrds_one_day_export.py --find-capitaliq
```

Capital IQ library and table names can vary by WRDS license, so treat this as a
discovery step instead of assuming one fixed schema name.

## 4. Inspect Tables

Once you identify a likely library, list its tables:

```bash
python scripts/wrds_one_day_export.py --library <library_name> --list-tables
```

Describe a table before exporting it:

```bash
python scripts/wrds_one_day_export.py \
  --library <library_name> \
  --table <table_name> \
  --describe
```

## 5. Preview a Query

Create a SQL file, for example `query.sql`:

```sql
select *
from <library_name>.<table_name>
```

Run a small preview first:

```bash
python scripts/wrds_one_day_export.py \
  --sql-file query.sql \
  --limit 1000 \
  --output data/wrds_preview.parquet
```

## 6. Export the Full Dataset

After the preview looks right, remove the limit:

```bash
python scripts/wrds_one_day_export.py \
  --sql-file query.sql \
  --output data/wrds_export.parquet
```

CSV is also supported:

```bash
python scripts/wrds_one_day_export.py \
  --sql-file query.sql \
  --output data/wrds_export.csv
```

Use Parquet for larger ML datasets because it is usually smaller and faster to
load than CSV.

## 7. Practical One-Day Workflow

1. Run `--list-libraries` and save the output.
2. Run `--find-capitaliq`.
3. For each likely Capital IQ library, run `--list-tables`.
4. Describe the most relevant tables.
5. Export a 1,000-row preview to Parquet.
6. Confirm columns and row shape in Python or a notebook.
7. Run the full export.
8. Back up the exported files before the access window closes.

## Troubleshooting

If login fails, confirm your temporary pass includes WRDS username/password
access. Some access passes only support the WRDS web interface.

If `--find-capitaliq` does not show obvious matches, use `--list-libraries` and
search manually for names related to Capital IQ, CIQ, S&P, or SPGMI.

If Parquet export fails, install `pyarrow`:

```bash
python -m pip install pyarrow
```

If the export is too large, add filters to your SQL query before running the
full export.
