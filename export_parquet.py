import os
import json
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

IN_JSON = "wa_megamillions_cleaned.json"
OUT_DIR = "lottery_ai_export"
os.makedirs(OUT_DIR, exist_ok=True)

# 1) Per-draw Parquet
with open(IN_JSON, "r") as f:
    draws = json.load(f)

rows = []
for d in draws:
    n = sorted(d["numbers"])  # ensure consistent order
    rows.append({
        "draw_date": d["draw_date"],
        "n1": n[0], "n2": n[1], "n3": n[2], "n4": n[3], "n5": n[4],
        "mega_ball": d["mega_ball"]
    })

df = pd.DataFrame(rows)
df["draw_date"] = pd.to_datetime(df["draw_date"])

table = pa.Table.from_pandas(df)
pq.write_table(table, os.path.join(OUT_DIR, "draws.parquet"))

print("Wrote", os.path.join(OUT_DIR, "draws.parquet"))

