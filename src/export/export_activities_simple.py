"""Version simplifiee du calendrier : colonnes lisibles + couleurs par mois.

Colonnes : MONTH | DATE | TIME | DURATION | VENUE | COUNTRY | FORMAT |
           TYPE | STAFF CONCERNED | ACTIVITY | PARTICIPANTS/PARTNERS |
           OBJECTIVES, EXPECTED OUTCOMES | STATUS OF REPORT
DATE/TIME sont des valeurs natives Excel (yyyy-mm-dd / hh:mm).
DURATION exprimee en heures. Libelles et objectifs en anglais.
"""
import json
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from date_parser import parse_date_range, status_for

ROOT = Path(__file__).resolve().parents[2]
ENR = ROOT / "data" / "statistics" / "activities_enriched.json"
BOOK = ROOT / "data" / "processed" / "book_data.json"
NEWS_OBJ = ROOT / "data" / "processed" / "news_objectives.json"
TRANS = ROOT / "data" / "processed" / "translations.json"
OUT = ROOT / "output" / "final" / "AU-IAPSC_Activites_Mensuelles_2026.xlsx"
OUT.parent.mkdir(parents=True, exist_ok=True)

MONTHS_EN = {
    "2026-02": "February", "2026-03": "March", "2026-04": "April",
    "2026-05": "May", "2026-06": "June", "2026-07": "July",
    "2026-08": "August", "2026-09": "September", "2026-10": "October",
    "2026-11": "November", "2026-12": "December",
}
MONTH_ORDER = list(MONTHS_EN)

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

NEWS_MAP = {}
TRANS_MAP = {}


def tr(s):
    """Traduit une chaine via le cache MyMemory (fallback : original)."""
    v = clean(s)
    return TRANS_MAP.get(v, v) if v else ""


def extract_time(date_str):
    m = TIME_RE.search(date_str or "")
    return m.group(0).replace("h", ":") if m else ""


def clean(s):
    return (s or "").replace("\xa0", " ").strip()


def norm_key(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


HEADERS = ["MONTH", "DATE", "TIME", "DURATION (HOURS)", "VENUE", "COUNTRY",
           "FORMAT", "TYPE", "STAFF CONCERNED", "ACTIVITY",
           "PARTICIPANTS/PARTNERS",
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
    """Duree totale exprimee en heures (jours x 24 + plage horaire)."""
    import datetime as _dt
    days = (de - ds).days if (ds and de) else 0
    minutes = 0
    if ts and te:
        delta = _dt.timedelta(hours=te.hour, minutes=te.minute) - \
            _dt.timedelta(hours=ts.hour, minutes=ts.minute)
        minutes = int(delta.total_seconds() // 60)
        if minutes < 0:
            minutes += 24 * 60  # plage nocturne
    total = days * 1440 + minutes
    if total <= 0:
        return ""
    if total < 60:
        return f"{total} min"
    h, m = divmod(total, 60)
    return f"{h} h" + (f" {m:02d}" if m else "")


FORMAT_EN = {"Présentiel": "In person", "En ligne": "Online",
             "Hybride": "Hybrid"}
TYPE_EN = {"Réunion / Gouvernance": "Meeting / Governance",
           "Atelier / Formation": "Workshop / Training",
           "Mission / Voyage": "Mission / Travel",
           "Webinaire / Visio": "Webinar / Video call",
           "Projet / Partenariat": "Project / Partnership",
           "Autre": "Other"}

OBJECTIVES_BY_TYPE_EN = {
    "Meeting / Governance":
        "Strengthen AU-IAPSC institutional coordination and governance.",
    "Workshop / Training":
        "Strengthen the phytosanitary capacities of national organisations "
        "and African experts.",
    "Mission / Travel":
        "Contribute to regional phytosanitary harmonisation and the sharing "
        "of experience.",
    "Webinar / Video call":
        "Disseminate phytosanitary knowledge and promote remote technical "
        "exchanges.",
    "Project / Partnership":
        "Advance continental phytosanitary cooperation partnerships and "
        "projects.",
    "Other":
        "Contribute to the implementation of the AU-IAPSC phytosanitary "
        "mandate.",
}


def objectives_en(x, obj_fr):
    """English objectives: factual news-based text first, else type template."""
    key = f"{x['period']}|{norm_key(x['activity'])}"
    if key in NEWS_MAP:
        return NEWS_MAP[key].get("objective_en") or obj_fr
    t = x["activity"]
    etype = TYPE_EN.get(x["type"], "Other")
    base = OBJECTIVES_BY_TYPE_EN.get(etype, OBJECTIVES_BY_TYPE_EN["Other"])
    if "CPM" in t or "Conference of Parties" in t or "Conférence" in t:
        return ("Carry Africa's voice at the CIPV Conference of the Parties "
                "and contribute to the global phytosanitary agenda.")
    if "Banana Bunchy" in t or "BBTD" in t:
        return ("Strengthen Africa's coordination of banana bunchy top "
                "disease management through the STDF project.")
    if "IPPC" in t or "CIPV" in t or "Phytosanitary Convention" in t:
        return ("Contribute to the IPPC's regional work for Africa and to "
                "the harmonisation of phytosanitary measures.")
    if "CAADP" in t or "La H" in t or "Kampala" in t or "Havane" in t:
        return ("Support the domestication and implementation of CAADP "
                "guidelines for African agriculture.")
    if "Phytosanitary Programme" in t or "APP" in t or "ToT" in t \
            or "Train-the-Trainer" in t:
        return ("Deploy Phase 3 of the Africa Phytosanitary Programme and "
                "train trainers in member countries.")
    if "Day of Plant Health" in t or "IDPH" in t:
        return ("Celebrate the International Day of Plant Health and raise "
                "awareness of plant health's role in food security.")
    if "GreenPass" in t or "Seed" in t or "Semence" in t:
        return ("Facilitate regional exchanges of seeds and planting "
                "material in compliance with phytosanitary standards.")
    if "STDF" in t:
        return ("Ensure coordination of the STDF project on banana bunchy "
                "top disease management in Africa.")
    if "Biopesticide" in t or "biopesticide" in t:
        return ("Contribute to continental guidelines on biopesticides and "
                "chemical alternatives.")
    if "Steering Committee" in t:
        return ("Ensure AU-IAPSC governance and strategic steering.")
    return base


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
    global NEWS_MAP, TRANS_MAP
    NEWS_MAP = (json.loads(NEWS_OBJ.read_text(encoding="utf-8"))
                if NEWS_OBJ.exists() else {})
    TRANS_MAP = (json.loads(TRANS.read_text(encoding="utf-8"))
                 if TRANS.exists() else {})

    wb = Workbook()
    ws = wb.active
    ws.title = "Activities"
    ws.sheet_view.showGridLines = False

    NCOL = len(HEADERS)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=NCOL)
    t = ws.cell(1, 1,
                "ANNUAL ACTIVITY REPORT OF THE AFRICAN UNION INTER-AFRICAN "
                "PHYTO SANITARY COUNCIL — 2026")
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
        label = MONTHS_EN.get(per, per)
        sat_hex, tint_hex, mc_text = MONTH_COLORS.get(
            per, (GREEN, PALE, "FFFFFF"))
        month_fill = PatternFill("solid", fgColor=sat_hex)
        tint_fill = PatternFill("solid", fgColor=tint_hex)
        start = r
        for x, ds, de, ts, te in items:
            status = status_for(x["period"], ds, de, x["date"])
            obj = obj_map.get((x["period"], clean(x["activity"])), "")
            vals = [ds, ts, fmt_duration(ds, de, ts, te),
                    tr(x["venue"]), tr(x["country"]),
                    FORMAT_EN.get(clean(x["format"]), clean(x["format"])),
                    TYPE_EN.get(clean(x["type"]), clean(x["type"])),
                    tr(x["staff"]), tr(x["activity"]),
                    tr(x.get("partners", "")),
                    objectives_en(x, obj), status]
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
