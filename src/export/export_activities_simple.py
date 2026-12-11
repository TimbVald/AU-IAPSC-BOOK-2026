"""Version simplifiee du calendrier : colonnes lisibles + couleurs par mois.

Colonnes : MONTH | DATE | TIME | DURATION | VENUE | COUNTRY | FORMAT |
           TYPE | STAFF CONCERNED | ACTIVITY | OBJECTIVES | STATUS
DATE/TIME sont des valeurs natives Excel (yyyy-mm-dd / hh:mm).
"""
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from date_parser import parse_date_range, status_for

ROOT = Path(__file__).resolve().parents[2]
ENR = ROOT / "data" / "statistics" / "activities_enriched.json"
BOOK = ROOT / "data" / "processed" / "book_data.json"
OUT = ROOT / "output" / "final" / "AU-IAPSC_Activites_Mensuelles_2026.xlsx"
OUT.parent.mkdir(parents=True, exist_ok=True)

MONTHS_FR = {
    "2026-02": "Février", "2026-03": "Mars", "2026-04": "Avril",
    "2026-05": "Mai", "2026-06": "Juin", "2026-07": "Juillet",
    "2026-08": "Août", "2026-09": "Septembre", "2026-10": "Octobre",
    "2026-11": "Novembre", "2026-12": "Décembre",
}
MONTH_ORDER = list(MONTHS_FR)

GREEN = "1E7A44"
DEEP = "0B3D24"
CHAR = "263338"
BORDEAUX = "92203A"
PALE = "F2F9F9"
LINE = "D8E2DC"

thin = Side(style="thin", color=LINE)
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
HEAD_FILL = PatternFill("solid", fgColor=GREEN)

# memes couleurs mensuelles que la version complete
MONTH_COLORS = {
    "2026-02": ("1E7A44", "EAF4EE", "FFFFFF"),
    "2026-03": ("B07C00", "FDF2D0", "FFFFFF"),
    "2026-04": ("92203A", "F9ECF0", "FFFFFF"),
    "2026-05": ("2E7D5B", "E8F4EF", "FFFFFF"),
    "2026-06": ("9C8F00", "FAF6DC", "263338"),
    "2026-07": ("B03A2E", "FBEAE8", "FFFFFF"),
    "2026-08": ("5B7F2A", "EFF4E4", "FFFFFF"),
    "2026-09": ("0B3D24", "E4EEE8", "FFFFFF"),
    "2026-10": ("7D122C", "F0E3E8", "FFFFFF"),
    "2026-11": ("8F6D00", "F8EFD2", "FFFFFF"),
    "2026-12": ("1F4E79", "E8EEF7", "FFFFFF"),
}

HEAD_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Calibri", size=9.5, color=CHAR)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)

TIME_RE = __import__("re").compile(
    r"\d{1,2}[:hH]\d{2}\s*(?:[AP]\.?[Mm]\.?)?"
    r"(?:\s*[-–]\s*\d{1,2}[:hH]?\d{2}\s*(?:[AP]\.?[Mm]\.?)?)?")


def extract_time(date_str):
    m = TIME_RE.search(date_str or "")
    return m.group(0).replace("h", ":") if m else ""


def clean(s):
    return (s or "").replace("\xa0", " ").strip()


HEADERS = ["MONTH", "DATE", "TIME", "DURATION", "VENUE", "COUNTRY",
           "FORMAT", "TYPE", "STAFF CONCERNED", "ACTIVITY",
           "PARTICIPANTS/PARTIENERS",
           "OBJECTIVES, EXPECTED OUTCOMES", "STATUS OF REPORT"]
WIDTHS = [12, 12, 10, 10, 36, 14, 13, 14, 32, 52, 30, 52, 20]


def est_height(vals):
    lines = 1
    for v, w in zip(vals, WIDTHS):
        if not v:
            continue
        n = max(1, -(-len(str(v)) // max(int(w * 1.05), 8)))
        lines = max(lines, min(n, 12))
    return min(max(lines * 13 + 8, 26), 110)


def fmt_duration(ds, de, ts, te):
    """Duree lisible a partir des dates/heures parsees."""
    import datetime as _dt
    days = (de - ds).days if (ds and de) else 0
    minutes = 0
    if ts and te:
        delta = _dt.timedelta(hours=te.hour, minutes=te.minute) - \
            _dt.timedelta(hours=ts.hour, minutes=ts.minute)
        minutes = int(delta.total_seconds() // 60)
        if minutes < 0:
            minutes += 24 * 60  # plage nocturne
    if days <= 0 and minutes <= 0:
        return ""
    parts = []
    if days:
        parts.append(f"{days} j")
    if minutes:
        h, m = divmod(minutes, 60)
        parts.append(f"{h} h" + (f" {m:02d}" if m else ""))
    return " ".join(parts) if parts else ""


def month_key(x):
    """Mois d'affichage = mois de la date de debut parsee (sinon periode).
    Exception : les lignes de la matrice de décembre restent en décembre
    même si l'activité démarre fin novembre (ex. 30 nov. - 5 déc.)."""
    if x["period"] == "2026-12":
        return "2026-12"
    ds, _, _, _ = parse_date_range(x["date"], x["period"])
    return f"{ds.year}-{ds.month:02d}" if ds else x["period"]


def main():
    rows = json.loads(ENR.read_text(encoding="utf-8"))
    parsed = [(x, *parse_date_range(x["date"], x["period"])) for x in rows]

    # regroupement par mois de la date reelle, tri du plus recent au plus ancien
    groups = {}
    for item in parsed:
        groups.setdefault(month_key(item[0]), []).append(item)
    month_keys = sorted(groups)  # fevrier -> novembre

    book = json.loads(BOOK.read_text(encoding="utf-8"))
    obj_map = {}
    for m in book["months"].values():
        for a in m["activities"]:
            obj_map[(m["period"], clean(a["activity"]))] = a["objectives"]

    wb = Workbook()
    ws = wb.active
    ws.title = "Activités"
    ws.sheet_view.showGridLines = False

    NCOL = len(HEADERS)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=NCOL)
    t = ws.cell(1, 1,
                "RAPPORT DES ACTIVITÉS ANNUELLES DU CONSEIL PHYTOSANITAIRE "
                "INTER-AFRICAIN DE L'UNION AFRICAINE — 2026")
    t.font = Font(name="Calibri", size=13, bold=True, color=DEEP)
    t.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30

    for i, (h, w) in enumerate(zip(HEADERS, WIDTHS), 1):
        c = ws.cell(2, i, h)
        c.font = HEAD_FONT
        c.fill = HEAD_FILL
        c.alignment = CENTER
        c.border = BORDER
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[2].height = 34

    r = 3
    import datetime as _dt
    for per in month_keys:
        items = sorted(groups[per],
                       key=lambda it: (it[1] or _dt.date.max))
        label = MONTHS_FR.get(per, per)
        sat_hex, tint_hex, mc_text = MONTH_COLORS.get(
            per, (GREEN, PALE, "FFFFFF"))
        month_fill = PatternFill("solid", fgColor=sat_hex)
        tint_fill = PatternFill("solid", fgColor=tint_hex)
        start = r
        for x, ds, de, ts, te in items:
            status = status_for(x["period"], ds, de, x["date"])
            obj = obj_map.get((x["period"], clean(x["activity"])), "")
            vals = [ds, ts, fmt_duration(ds, de, ts, te),
                    clean(x["venue"]), clean(x["country"]),
                    clean(x["format"]), clean(x["type"]),
                    clean(x["staff"]), clean(x["activity"]),
                    clean(x.get("partners", "")),
                    clean(obj), status]
            ws.row_dimensions[r].height = est_height(
                [str(v) if v else "" for v in vals])
            for col, val in enumerate(vals, 2):
                c = ws.cell(r, col, val if val else None)
                if col == 2 and ds:
                    c.number_format = "yyyy-mm-dd"
                elif col == 3 and ts:
                    c.number_format = "hh:mm"
                c.font = BODY_FONT
                c.border = BORDER
                c.alignment = Alignment(wrap_text=True, vertical="center")
                c.fill = tint_fill
            r += 1
        if r - start > 1:
            ws.merge_cells(start_row=start, start_column=1,
                           end_row=r - 1, end_column=1)
        for rr in range(start, r):
            cc = ws.cell(rr, 1)
            cc.fill = month_fill
            cc.border = BORDER
        mc = ws.cell(start, 1, f"{label.upper()}\n2026")
        mc.font = Font(name="Calibri", size=11, bold=True, color=mc_text)
        mc.alignment = CENTER

    ws.freeze_panes = "B3"
    ws.auto_filter.ref = f"A2:M{r - 1}"

    wb.save(OUT)
    print("xlsx ->", OUT)
    print("lignes:", len(rows))


if __name__ == "__main__":
    main()
