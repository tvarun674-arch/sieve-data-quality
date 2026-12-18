# Sieve · Quality monitoring

[Open demo](https://vt674-sieve-data-quality.vercel.app) · [Query one slice](https://vt674-sieve-data-quality.vercel.app/api/report?month=2010-12)

Inject a negative price every 127th row across both raw sheets. Flag possible duplicates, missing fields and free lines independently. Investigate the overlapping December extracts before removing duplicates. Missing IDs can be guest sales.

## Rebuild

[UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) by Daqing Chen, CC BY 4.0. Save the original ZIP as retail.zip.

Use Python 3.12 and place any input ZIP beside pipeline.py or set DATA_DIR to its directory.

```sh
python -m pip install -r requirements-dev.txt
python pipeline.py
python -m unittest -v
python -m http.server 8000 --directory public
```

For a local preview first create public and copy only index.html and report.json into it. The page falls back to the JSON file when the API is unavailable.

## Data flow

Python transforms the inputs into local SQLite tables in work.sqlite and atomically publishes report.json. Each row represents a unique combination of **month**. The read-only Node endpoint serves the published snapshot and accepts an optional month filter. The web client exports the selection as CSV. Changes in the browser are local.

## Operations

Run the tests before release. If reconciliation fails, retain the previous report and review the source. Deploy only index.html, report.json and api/report.js to Vercel. Batch processing runs separately. Keep raw data and local databases private.

For Azure, upload report.json to an authorized ADLS volume. Import databricks.py as a notebook and supply the source path and an unused Delta destination. It validates the grain and writes an analytical result. Use a unique run path for each invocation. This optional Spark step requires a configured workspace and was not part of the hosted run.
