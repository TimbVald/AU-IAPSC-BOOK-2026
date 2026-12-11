"""Construit data/processed/translations.json : fr -> en pour les champs
texte des activites (activity, venue, country, partners, staff).

Source : MyMemory API (gratuit, ~50k caracteres/jour avec email).
Le cache permet de relancer sans re-traduire.
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "export"))
ENR = ROOT / "data" / "statistics" / "activities_enriched.json"
CACHE = ROOT / "data" / "processed" / "translations.json"
EMAIL = "devin@cognition.ai"
DELAY = 0.35
MAX_Q = 480  #MyMemory limite la taille des requetes


def clean(s):
    return (s or "").replace("\xa0", " ").strip()


def collect():
    rows = json.loads(ENR.read_text(encoding="utf-8"))
    fields = ["activity", "venue", "country", "partners", "staff"]
    vals = set()
    for r in rows:
        for f in fields:
            v = clean(r.get(f))
            if v:
                vals.add(v)
    return sorted(vals)


def mymemory(text):
    url = ("https://api.mymemory.translated.net/get?"
           + urllib.parse.urlencode({
               "q": text, "langpair": "fr|en", "de": EMAIL}))
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    d = json.loads(urllib.request.urlopen(req, timeout=30).read())
    rd = d.get("responseData", {})
    if rd.get("translatedText") and "MYMEMORY WARNING" not in rd["translatedText"]:
        return rd["translatedText"]
    return None


def translate(text, cache):
    if text in cache:
        return cache[text]
    if len(text) <= MAX_Q:
        res = mymemory(text)
        out = res if res else text
    else:
        # decoupe sur les separateurs naturels
        parts = re.split(r"(; |, | - | — )", text)
        buf, out = "", []
        for p in parts:
            if len(buf) + len(p) > MAX_Q and buf:
                out.append(mymemory(buf) or buf)
                buf = ""
            buf += p
        if buf:
            out.append(mymemory(buf) or buf)
        out = "".join(out)
    cache[text] = out
    return out


def main():
    vals = collect()
    cache = json.loads(CACHE.read_text(encoding="utf-8")) \
        if CACHE.exists() else {}
    todo = [v for v in vals if v not in cache]
    print(f"{len(vals)} chaines uniques, {len(todo)} a traduire, "
          f"{sum(len(v) for v in todo)} caracteres")
    for i, v in enumerate(todo, 1):
        for attempt in range(3):
            try:
                translate(v, cache)
                break
            except Exception as e:
                print(f"  [{i}/{len(todo)}] retry{attempt} {v[:50]}: {e}")
                time.sleep(5 * (attempt + 1))
        else:
            cache[v] = v  # garde l'original en cas d'echec
        if i % 20 == 0:
            CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1),
                             encoding="utf-8")
            print(f"  ... {i}/{len(todo)}")
        time.sleep(DELAY)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1),
                     encoding="utf-8")
    print(f"OK -> {CACHE} ({len(cache)} entrees)")


if __name__ == "__main__":
    main()
