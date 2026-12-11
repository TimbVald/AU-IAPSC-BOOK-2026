import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from date_parser import parse_date_range

rows = json.loads(
    (Path(__file__).resolve().parents[2] / "data/statistics/activities_enriched.json")
    .read_text(encoding="utf-8"))

n = 0
for x in rows:
    ds, de, ts, te = parse_date_range(x["date"], x["period"])
    pm = int(x["period"][-2:])
    flag = ""
    if ds and ds.month != pm:
        flag = " <== MOIS DIFF"
    if ds is None:
        flag = " <== SANS DATE"
    if flag:
        n += 1
        print(x["period"], "|", repr(x["date"][:70]), "->", ds, de, ts, te, flag)
print("total flags:", n)
