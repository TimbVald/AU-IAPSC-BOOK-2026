"""Rapproche les articles du site au-iapsc.org avec les activites des matrices.

Sortie : data/processed/article_matches.json
  - articles dedupliques
  - pour chaque article : meilleur(s) candidat(s) activite + score
  - pour chaque activite : article retenu si score >= SEUIL
"""
import json, re, unicodedata
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLES = ROOT / "data/raw/news_articles.json"
ACTIVITIES = ROOT / "data/statistics/activities_enriched.json"
OUT = ROOT / "data/processed/article_matches.json"

SEUIL = 0.45  # score combine titre+mots-cles ; revue manuelle en dessous de 0.6

STOP = set("""the a an and or of to in for on with at by from as is are was were be been
au iapsc african union inter phytosanitary council africa s au's""".split())


def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower()


def tokens(s):
    return {t for t in re.findall(r"[a-z0-9]+", norm(s)) if t not in STOP and len(t) > 2}


def sim(a, b):
    return SequenceMatcher(None, norm(a), norm(b)).ratio()


def score(article, act):
    """Score 0..1 combinant titre et recouvrement de mots-cles."""
    ta = tokens(article["title"] + " " + article["excerpt"])
    tb = tokens(act["activity"] + " " + (act.get("objectives") or ""))
    jac = len(ta & tb) / max(1, len(ta | tb))
    title_sim = sim(article["title"], act["activity"])
    return 0.55 * jac + 0.45 * title_sim


def dedup(articles):
    """Fusionne les paires d'articles identiques (slug long/court)."""
    kept = []
    for a in articles:
        dup = None
        for k in kept:
            if sim(a["title"], k["title"]) > 0.75 or \
               (a["excerpt"][:120] and a["excerpt"][:120] == k["excerpt"][:120]):
                dup = k
                break
        if dup:
            dup["alt_links"].append(a["link"])
        else:
            a["alt_links"] = []
            kept.append(a)
    return kept


def main():
    articles = json.loads(ARTICLES.read_text(encoding="utf-8"))
    acts = json.loads(ACTIVITIES.read_text(encoding="utf-8"))
    articles = dedup(articles)

    results = []
    for art in articles:
        scored = sorted(
            ((score(art, a), i, a) for i, a in enumerate(acts)),
            key=lambda x: -x[0])
        top = [{"score": round(s, 3), "period": a["period"],
                "activity": a["activity"]} for s, i, a in scored[:3]]
        results.append({**art, "matches": top})

    # vue par activite
    per_act = {}
    for r in results:
        for m in r["matches"]:
            if m["score"] >= SEUIL:
                key = (m["period"], m["activity"])
                cur = per_act.get(key)
                if not cur or m["score"] > cur["score"]:
                    per_act[key] = {"score": m["score"], "article": r["title"],
                                    "date": r["date"], "link": r["link"],
                                    "excerpt": r["excerpt"]}

    payload = {"threshold": SEUIL,
               "n_articles": len(articles),
               "articles": results,
               "matched_activities": len(per_act)}
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"{len(articles)} articles dedupliques -> {len(per_act)} activites matchees")
    for k, v in sorted(per_act.items()):
        flag = "OK " if v["score"] >= 0.6 else "REVIEW"
        print(f"{flag} {v['score']:.2f} {k[0]} | {k[1][:60]} <- {v['article'][:60]}")


if __name__ == "__main__":
    main()
