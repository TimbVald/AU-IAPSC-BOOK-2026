import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from date_parser import parse_date_range

ROOT = Path(__file__).resolve().parents[2]
rows = json.loads(
    (ROOT / "data/statistics/activities_enriched.json").read_text(encoding="utf-8"))

# toutes les lignes datees en avril
apr = [(x["period"], x["date"], x["activity"]) for x in rows
       if "april" in x["date"].lower() or "avril" in x["date"].lower()
       or "04/" in x["date"] or "/04" in x["date"]]
for p, d, a in apr:
    print(p, "|", d[:60], "|", a[:60])
