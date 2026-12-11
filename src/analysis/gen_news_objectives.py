"""Cree data/processed/news_objectives.json : objectifs factuels tires des
articles au-iapsc.org, indexes par "period|norm_activity".

Chaque entree est validee contre activities_enriched.json (1 seule activite).
Champs : objective (FR, livre) / objective_en (exports Excel EN).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENR = ROOT / "data/statistics/activities_enriched.json"
OUT = ROOT / "data/processed/news_objectives.json"


def norm_activity(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


# (period, activity_prefix, article, url, objectif FR, objectif EN)
NEWS = [
    ("2026-02", "AU-IAPSC 19th",
     "AU-IAPSC Steering Committee Convenes to Strengthen Africa's Plant Health Systems",
     "https://au-iapsc.org/au-iapsc-steering-committee-convenes-to-strengthen-africas-plant-health-systems/",
     "Tenir la 19e session du Comité de pilotage de l'AU-IAPSC à Entebbe (Ouganda) "
     "pour renforcer la gouvernance et les systèmes de santé des végétaux en Afrique.",
     "Hold the 19th session of the AU-IAPSC Steering Committee in Entebbe "
     "(Uganda) to strengthen governance and plant health systems in Africa."),
    ("2026-02", "Launch of Banana Bunchy Top Disease STDF Project",
     "Africa Launches Regional Initiative to Combat Banana Bunchy Top Disease",
     "https://au-iapsc.org/africa-launches-regional-initiative-to-combat-banana-bunchy-top-disease/",
     "Lancer à Entebbe l'initiative régionale de lutte contre le bunchy top de la "
     "bananier dans le cadre du projet STDF « A Regional Approach ».",
     "Launch in Entebbe the regional initiative to combat banana bunchy top "
     "disease under the STDF \"A Regional Approach\" project."),
    ("2026-02", "AU-IAPSC Pre-CPM 20",
     "Preparations Intensify for Pre-CPM20 Ahead of Major Global Plant Health Meeting",
     "https://au-iapsc.org/preparations-intensify-for-pre-cpm20-ahead-of-major-global-plant-health-meeting/",
     "Préparer la 20e session de la Commission des mesures phytosanitaires (CPM-20) "
     "et consolider les contributions africaines aux travaux de la CIPV.",
     "Prepare the 20th session of the Commission on Phytosanitary Measures "
     "(CPM-20) and consolidate Africa's contributions to IPPC work."),
    ("2026-03", "CPM 20-2026",
     "Africa Phytosanitary Programme (APP) – 20th session of the Commission on Phytosanitary Measures (CPM)",
     "https://au-iapsc.org/africa-phytosanitary-programme-app-20th-session-of-the-commission-on-phytosanitary-measures-cpm/",
     "Participer à la CPM-20 à Rome et présenter la session thématique du Programme "
     "Phytosanitaire Africain (APP) auprès de la communauté phytosanitaire mondiale.",
     "Take part in CPM-20 in Rome and present the Africa Phytosanitary "
     "Programme (APP) side session to the global phytosanitary community."),
    ("2026-05", "Celebration of the International Day of Plant Health",
     "Africa Urged to Strengthen Plant Biosecurity to Safeguard Food Security",
     "https://au-iapsc.org/africa-urged-to-strengthen-plant-biosecurity-to-safeguard-food-security/",
     "Marquer la Journée internationale de la santé des végétaux par un webinaire "
     "de haut niveau sur la biosécurité végétale au service de la sécurité alimentaire.",
     "Mark the International Day of Plant Health with a high-level webinar on "
     "plant biosecurity for food security."),
    ("2026-11", "Atelier de renforcement des Capacités des personnels de terrain",
     "Bafoussam, Cameroun: Des contrôles mieux coordonnés contre les pesticides illicites",
     "https://au-iapsc.org/bafoussam-cameroun-des-controles-mieux-coordonnes-contre-les-pesticides-illicites/",
     "Renforcer les capacités d'une quarantaine d'agents du MINADER, du MINCOMMERCE, "
     "des Douanes et de la Gendarmerie nationale pour reconnaître les pesticides "
     "contrefaits et coordonner les contrôles à Bafoussam.",
     "Strengthen the capacity of some forty MINADER, MINCOMMERCE, Customs and "
     "Gendarmerie officers to spot counterfeit pesticides and coordinate "
     "controls in Bafoussam."),
    ("2026-11", "Leveraging EU-African public",
     "AU-IAPSC, CIRAD and COLEAD meet in Brussels",
     "https://au-iapsc.org/au-iapsc-cirad-and-colead-meet-in-brussels/",
     "Échanger avec CIRAD et COLEAD à Bruxelles sur la recherche et la coopération "
     "technique pour une gestion durable des ravageurs en horticulture africaine.",
     "Exchange with CIRAD and COLEAD in Brussels on research and technical "
     "cooperation for sustainable pest management in African horticulture."),
]


def main():
    rows = json.loads(ENR.read_text(encoding="utf-8"))
    by_key = {}
    for r in rows:
        by_key.setdefault((r["period"], norm_activity(r["activity"])), []).append(r)

    out, errors = {}, []
    for period, prefix, article, url, obj_fr, obj_en in NEWS:
        cands = [k for (p, k) in by_key if p == period
                 and k.startswith(norm_activity(prefix))]
        if len(cands) != 1:
            errors.append(f"{period}|{prefix}: {len(cands)} candidats {cands}")
            continue
        key = f"{period}|{cands[0]}"
        out[key] = {"article": article, "link": url, "objective": obj_fr,
                    "objective_en": obj_en,
                    "activity": by_key[(period, cands[0])][0]["activity"]}

    if errors:
        print("ERREURS:")
        print("\n".join(errors))
        raise SystemExit(1)

    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(out)} objectifs depuis articles -> {OUT}")
    for k in out:
        print(" ", k)


if __name__ == "__main__":
    main()
