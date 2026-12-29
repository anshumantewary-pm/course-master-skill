# /// script
# requires-python = ">=3.10"
# dependencies = ["requests>=2.31", "truststore>=0.9", "yt-dlp"]
# ///
"""Search open course material on a topic. No API key needed.

    uv run find_sources.py "negotiation" [--limit 12] [--json] [--only mit,openstax,youtube]

Searches MIT Learn (which includes MIT OpenCourseWare), OpenStax textbooks and YouTube, then prints one
ranked list. The ranking is a rough first sort on title match, openness and publisher: read before trusting it.
"""
import argparse
import json
import re
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

try:
    import requests
    import truststore
    import yt_dlp
except ImportError as e:
    print(f"Missing package: {e.name}. Run:  pip install requests truststore yt-dlp", file=sys.stderr)
    sys.exit(2)

truststore.inject_into_ssl()  # use the computer's own certificate store

UA = "course-master-skill/1.0 (personal study tool)"
MIT = "https://api.learn.mit.edu/api/v1/learning_resources_search/"
OPENSTAX = "https://openstax.org/apps/cms/api/v2/pages/"
MUSIC = re.compile(r"\b(official (music )?(video|audio)|music video|lyrics?|lyrical|remix|dj|feat|ft|mixtape|songs?|full album|trailer)\b", re.I)
STOP = set("a an and the of for to in on with how what is are your my from by at or basics introduction intro learn course".split())
# Channels run by universities or established educators; a match lifts a video in the ranking, nothing more.
ACADEMIC = re.compile(
    r"\b(mit opencourseware|yalecourses|stanford|harvard|princeton|wharton|columbia|cornell|dartmouth|brown university|"
    r"university|universit[aäéy]\w*|nptel\w*|iit|iim\w*|swayam|college|business school|lse|oxford|cambridge|"
    r"aswath damodaran|crashcourse|khan academy|3blue1brown|gresham|cs50|talks at google|ted|tedx talks)\b", re.I)


def words(text):
    """Lower-case words. Splits on punctuation by Unicode category so Hindi vowel signs stay inside words."""
    text = unicodedata.normalize("NFKC", text or "").lower()
    out = "".join(c if unicodedata.category(c)[0] in "LMN" else " " for c in text).split()
    return [w[:-1] if len(w) > 4 and w.isascii() and w.endswith("s") and not w.endswith("ss") else w for w in out]


def fit(topic, title, extra=""):
    """0 to 1: share of topic words found, counting a title hit double an extra-text hit."""
    want = [w for w in words(topic) if w not in STOP] or words(topic)
    if not want:
        return 0.0
    t, x = set(words(title)), set(words(extra))
    return sum(1.0 if w in t else 0.5 if w in x else 0.0 for w in want) / len(want)


def get(url, **params):
    r = requests.get(url, params=params, headers={"User-Agent": UA}, timeout=30)
    r.raise_for_status()
    return r.json()


def clock(seconds):
    if not seconds:
        return ""
    s = int(seconds)
    return f"{s // 3600}:{s % 3600 // 60:02}:{s % 60:02}" if s >= 3600 else f"{s // 60}:{s % 60:02}"


def search_mit(topic, n):
    # Three narrow queries: one broad query fills up with single lecture videos and paid executive courses.
    queries = [dict(offered_by="ocw", resource_type="course"), dict(free="true"), dict(free="false", resource_type="course")]
    results = [r for i, extra in enumerate(queries) for r in get(MIT, q=topic, limit=n if i < 2 else 3, **extra).get("results", [])]
    out, seen = [], set()
    for r in results:
        url = r.get("url") or ""
        if not url or r["id"] in seen or r.get("resource_type") in ("podcast", "podcast_episode"):
            continue
        seen.add(r["id"])
        ocw = "ocw.mit.edu" in url
        prices = [p for p in r.get("prices") or [] if float(p or 0) > 0]
        years = [x.get("year") for x in r.get("runs") or [] if x.get("year")]
        seconds = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", (r.get("video") or {}).get("duration") or "")
        out.append({
            "title": (r.get("title") or "").strip(),
            "publisher": (r.get("platform") or r.get("offered_by") or {}).get("name") or "MIT",
            "url": url, "type": (r.get("resource_type") or "").replace("_", " "),
            "licence": "CC BY-NC-SA 4.0" if ocw else "unknown",
            "cost": "free" if r.get("free") else f"paid ({prices[0]} USD)" if prices else "paid",
            "duration": clock(sum(int(g or 0) * m for g, m in zip(seconds.groups(), (3600, 60, 1)))) if seconds
                        else "" if ocw else r.get("duration") or "",
            "year": str(max(years)) if years else "",
            "_text": re.sub(r"<[^>]+>", " ", r.get("description") or ""), "_authority": 3 if ocw else 2.5,
        })
    return out


def search_openstax(topic, n):
    items = get(OPENSTAX, type="books.Book", limit=250,
                fields="title,license_name,license_url,book_state,search_description").get("items", [])
    out = []
    for b in items:
        meta = b.get("meta", {})
        if b.get("book_state") != "live" or fit(topic, b["title"], meta.get("search_description")) < 0.5:
            continue
        m = re.search(r"licenses/([a-z-]+)/([\d.]+)", b.get("license_url") or "")
        out.append({
            "title": b["title"], "publisher": "OpenStax", "type": "textbook", "cost": "free", "duration": "", "year": "",
            "url": f"https://openstax.org/details/books/{meta.get('slug')}",
            "licence": f"CC {m[1].upper()} {m[2]}" if m else b.get("license_name") or "unknown",
            "_text": meta.get("search_description") or "", "_authority": 3,
        })
    return sorted(out, key=lambda b: -fit(topic, b["title"], b["_text"]))[:n]


def search_youtube(topic, n):
    class Quiet:
        def debug(self, m): pass
        warning = error = debug
    opts = {"quiet": True, "extract_flat": True, "skip_download": True, "logger": Quiet()}
    out, seen = [], set()
    with yt_dlp.YoutubeDL(opts) as y:
        for q in (f"{topic} university lecture", topic):
            for v in (y.extract_info(f"ytsearch{n}:{q}", download=False) or {}).get("entries") or []:
                if not v or v["id"] in seen or (v.get("duration") or 0) < 180:  # skip shorts, clips and live streams
                    continue
                seen.add(v["id"])
                channel = v.get("channel") or v.get("uploader") or ""
                if MUSIC.search(v.get("title") or "") and not MUSIC.search(topic) and not ACADEMIC.search(channel):
                    continue
                out.append({
                    "title": v.get("title") or "", "publisher": f"{channel} (YouTube)", "type": "video",
                    "url": f"https://www.youtube.com/watch?v={v['id']}", "licence": "unknown", "cost": "free",
                    "duration": clock(v.get("duration")), "year": "", "_text": "",
                    "_authority": 2 if ACADEMIC.search(channel) else 0.5,
                })
    return out


PROVIDERS = {"mit": search_mit, "openstax": search_openstax, "youtube": search_youtube}


def main():
    ap = argparse.ArgumentParser(description="Find open course material on a topic.")
    ap.add_argument("topic")
    ap.add_argument("--limit", type=int, default=12, help="results to print (default 12)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    ap.add_argument("--only", default="mit,openstax,youtube", help="providers to use, comma separated")
    a = ap.parse_intermixed_args()
    if not a.topic.strip() or a.limit < 1:
        ap.error("give a topic and a --limit of 1 or more")
    chosen = [p.strip() for p in a.only.split(",") if p.strip()]
    if not chosen or set(chosen) - set(PROVIDERS):
        ap.error(f"--only takes: {', '.join(PROVIDERS)}")

    found, failed = [], []
    with ThreadPoolExecutor(len(chosen)) as pool:
        jobs = {p: pool.submit(PROVIDERS[p], a.topic, max(5, min(a.limit, 25))) for p in chosen}
        for p, job in jobs.items():
            try:
                for rank, r in enumerate(job.result()):
                    f = fit(a.topic, r["title"], r.pop("_text"))
                    if p == "mit" and f < 0.5:  # MIT pads its results with loosely related courses
                        continue
                    r["score"] = round(5 * f + r.pop("_authority") + (1.5 if r["licence"].startswith("CC") else 0)
                                       - (4 if r["cost"].startswith("paid") else 0) - 0.08 * rank
                                       + (0.5 if r["type"] in ("course", "textbook") else 0), 2)
                    r["_provider"] = p
                    found.append(r)
            except Exception as e:  # one provider failing must not stop the others
                failed.append(p)
                reason = (str(e).splitlines() or [type(e).__name__])[0][:160]
                print(f"warning: {p} search failed: {reason}", file=sys.stderr)
    found.sort(key=lambda r: -r["score"])
    # Keep variety: one provider fills at most 60% of the list while others still have something to offer.
    cap, count, first, rest = max(1, round(a.limit * 0.6)), {}, [], []
    for r in found:
        p = r.pop("_provider")
        count[p] = count.get(p, 0) + 1
        (first if count[p] <= cap else rest).append(r)
    found = sorted((first + rest)[:a.limit], key=lambda r: -r["score"])

    if a.json:
        print(json.dumps(found, ensure_ascii=False, indent=2))
    else:
        for i, r in enumerate(found, 1):
            facts = [r["publisher"], r["type"], r["year"], r["duration"], r["cost"], f"licence: {r['licence']}"]
            print(f"{i:>2}. {r['title']}\n    {' | '.join(x for x in facts if x)}\n    {r['url']}")
        if not found:
            print("Nothing found. Try a broader or differently worded topic.")
        elif "mit" in chosen and "mit" not in failed and not any("mit" in r["url"] for r in found):
            print("\nNothing from MIT matched. It wants every word to match, so try a shorter topic too.")
        print("\nOnly MIT, OpenStax and YouTube are searched here. For Yale, Harvard, Stanford, NPTEL, IIMs and others, "
              "use web search with the queries in references/catalogue.md.")
    sys.exit(1 if len(failed) == len(chosen) else 0)


if __name__ == "__main__":
    main()
