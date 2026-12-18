import os, json, sqlite3, zipfile
from pathlib import Path
import pandas as pd
import numpy as np

root = Path(os.getenv("DATA_DIR", "."))
db = sqlite3.connect("work.sqlite")


def save(df, name):
    df.to_sql(name, db, index=False, if_exists="replace", chunksize=5000)


def sql(query):
    return pd.read_sql_query(query, db)


def publish(frame):
    assert len(frame) and not frame.isna().any().any()
    save(frame, "report")
    Path("report.tmp").write_text(frame.to_json(orient="records", double_precision=3))
    Path("report.tmp").replace("report.json")
    print(frame.shape, frame.head(2))


with zipfile.ZipFile(root / "retail.zip") as z:
    sheets = pd.read_excel(
        __import__("io").BytesIO(z.read(z.namelist()[0])),
        sheet_name=None,
        engine="calamine",
    )
raw = pd.concat(sheets.values(), ignore_index=True)
raw["month"] = raw.InvoiceDate.dt.strftime("%Y-%m")

raw["injected"] = False
raw.loc[::127, "Price"] = -1
raw.loc[::127, "injected"] = True
checks = pd.DataFrame(
    dict(
        customer=raw["Customer ID"].isna(),
        description=raw.Description.isna(),
        price=raw.Price.lt(0),
        duplicate=raw.duplicated(subset=list(raw.columns[:8])),
        zero=raw.Price.eq(0),
    )
)
bad = checks.any(axis=1)
save(raw[bad].join(checks.add_prefix("flag_")), "quarantine")
publish(
    checks.assign(rejected=bad, rows=1, month=raw.month)
    .groupby("month")
    .sum()
    .reset_index()
)
