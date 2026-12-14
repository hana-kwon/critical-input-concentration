"""Extract the critical-input HS6 flows from CEPII BACI HS17 (V202601), 2017-2024.

Input : data/raw/BACI_HS17_V202601.zip               (download from CEPII, see data/raw/README.md)
Output: data/interim/baci_critical_2017_2024.csv.gz   (flow-level subset: exporter i, importer j, product k, year t)
        outputs/product_list_check.csv                (each HS6 code with BACI's official description)

The product groups in config/hs_groups.csv were fixed before any trade value was looked at.
Every code is checked against the product list shipped with this BACI release; the script stops
if a code is missing.

Run: python src/01_extract_baci.py   (about 10 minutes; streams the yearly CSVs out of the zip)
"""
import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / "data" / "raw" / "BACI_HS17_V202601.zip"
OUT_FLOWS = ROOT / "data" / "interim" / "baci_critical_2017_2024.csv.gz"
OUT_CHECK = ROOT / "outputs" / "product_list_check.csv"

groups = pd.read_csv(ROOT / "config" / "hs_groups.csv", dtype=str)
CODE2GROUP = {int(c): g for g, cs in zip(groups.group, groups.hs6) for c in cs.split(";")}

if not ZIP.exists():
    sys.exit(f"Missing {ZIP}. Download BACI HS17 V202601 from CEPII first (see data/raw/README.md).")

zf = zipfile.ZipFile(ZIP)
names = zf.namelist()

# Check each HS6 code against the product list of this BACI release.
pc = pd.read_csv(zf.open(next(n for n in names if n.lower().startswith("product_codes"))), dtype=str)
pc.columns = [c.strip().lower() for c in pc.columns]
pc["code"] = pd.to_numeric(pc["code"], errors="coerce")
chk = pd.DataFrame({"code": list(CODE2GROUP), "group": list(CODE2GROUP.values())})
chk = chk.merge(pc[["code", "description"]], on="code", how="left")
OUT_CHECK.parent.mkdir(exist_ok=True)
chk.to_csv(OUT_CHECK, index=False)
if chk["description"].isna().any():
    sys.exit(f"Codes not in the BACI HS17 product list: {chk.loc[chk.description.isna(), 'code'].tolist()}")

parts = []
for n in sorted(n for n in names if n.startswith("BACI_HS17_Y")):
    rows = 0
    for chunk in pd.read_csv(zf.open(n), chunksize=3_000_000,
                             dtype={"t": "int16", "i": "int32", "j": "int32", "k": "int64"},
                             na_values=["NA", "   NA"]):
        rows += len(chunk)
        parts.append(chunk[chunk["k"].isin(CODE2GROUP)])
    print(f"{n}: {rows:,} rows read")

df = pd.concat(parts, ignore_index=True)
df["v"] = pd.to_numeric(df["v"], errors="coerce")  # value, thousand current USD
df["q"] = pd.to_numeric(df["q"], errors="coerce")  # quantity, metric tons
df["group"] = df["k"].map(CODE2GROUP)
OUT_FLOWS.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT_FLOWS, index=False)
print(f"wrote {OUT_FLOWS} ({len(df):,} flows)")
print(df.groupby(["group", "t"])["v"].sum().unstack().round(0).to_string())
