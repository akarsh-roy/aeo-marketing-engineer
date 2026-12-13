#!/usr/bin/env python3
"""Competitor ad research: what are rivals running, which angles last, and where's the gap?

Takes a list of competitors, pulls their ads from Meta's Ad Library API (and any
ads you noted by hand from Google's Ads Transparency Center or elsewhere), and
writes a research file plus a one-page brief:

  - each competitor's longest-running ads (an ad that keeps running is usually paying back);
  - which angles the market uses (price, proof, speed, pain, comparison, free offer, ...);
  - the angles nobody uses, which are the openings for you.

Usage:
  # live, from Meta's Ad Library API (needs META_ACCESS_TOKEN, see README)
  python3 ad_library_research.py --competitors competitors.csv --countries DE,FR,IE --out research.json

  # offline, from saved Ad Library JSON and/or hand-noted ads
  python3 ad_library_research.py --competitors competitors.csv --saved meta_ads.json --manual manual_ads.csv \
      --out research.json --brief brief.md

What the Ad Library API returns (Meta's own rule): commercial ads only if they were
delivered in the EU (and associated territories); outside that, only ads about
social issues, elections or politics. No spend or impressions for commercial ads.
US-only rivals therefore need the hand-noted route (--manual).

Python 3.9+, standard library only. Read-only.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from collections import Counter, defaultdict

VERSION = "1.0"
GRAPH = "https://graph.facebook.com/v25.0/ads_archive"
FIELDS = ",".join([
    "id", "page_id", "page_name", "ad_creative_bodies", "ad_creative_link_titles",
    "ad_creative_link_descriptions", "ad_creative_link_captions", "ad_delivery_start_time",
    "ad_delivery_stop_time", "ad_snapshot_url", "publisher_platforms", "languages",
])

# Angle -> words that signal it. Lower-case, matched on word boundaries.
ANGLES = {
    "price / discount": ["% off", "discount", "save", "cheaper", "lowest price", "per month", "/mo", "deal", "sale", "$"],
    "free offer": ["free", "no credit card", "free trial", "free report", "free audit", "try it free"],
    "social proof": ["reviews", "rated", "trusted by", "stars", "★", "loved by", "join over", "customers love"],
    "speed / ease": ["minutes", "in seconds", "fast", "quick", "easy", "simple", "one click", "instantly"],
    "pain / fear": ["losing", "missing", "stop", "tired of", "struggle", "don't let", "before it's too late", "invisible"],
    "comparison": [" vs ", "versus", "alternative", "better than", "switch from", "unlike"],
    "authority / data": ["study", "data", "research", "report shows", "according to", "survey"],
    "outcome / results": ["more customers", "more leads", "grow", "increase", "revenue", "results", "booked", "calls"],
    "urgency": ["today only", "limited time", "ends soon", "ends tonight", "last chance", "spots left", "don't wait"],
    "AI / new channel": ["chatgpt", "ai ", "a.i.", "gemini", "perplexity", "ai search", "ai overviews", "answer engine"],
}
CTA_WORDS = ["get", "book", "start", "try", "learn more", "shop", "sign up", "download", "claim", "see", "check"]


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": f"ad-library-research/{VERSION}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def meta_ads_for(page_id, countries, token, limit=200):
    """All ads (active and inactive) for one Facebook page, via the Ad Library API."""
    params = {
        "access_token": token,
        "search_page_ids": json.dumps([page_id]),
        "ad_reached_countries": json.dumps(countries),
        "ad_active_status": "ALL",
        "ad_type": "ALL",
        "fields": FIELDS,
        "limit": "100",
    }
    url = GRAPH + "?" + urllib.parse.urlencode(params)
    out = []
    while url and len(out) < limit:
        data = fetch_json(url)
        out += data.get("data", [])
        url = data.get("paging", {}).get("next")
    return out


def norm_meta(ad, competitor):
    body = " ".join(ad.get("ad_creative_bodies") or [])
    title = " ".join(ad.get("ad_creative_link_titles") or [])
    desc = " ".join(ad.get("ad_creative_link_descriptions") or [])
    return {
        "competitor": competitor, "platform": "meta", "id": ad.get("id"),
        "text": " ".join(x for x in (body, title, desc) if x).strip(),
        "headline": title, "start": (ad.get("ad_delivery_start_time") or "")[:10],
        "stop": (ad.get("ad_delivery_stop_time") or "")[:10],
        "url": ad.get("ad_snapshot_url", ""), "placements": ad.get("publisher_platforms") or [],
    }


def read_manual(path):
    """Hand-noted ads: competitor,platform,text,headline,first_seen,last_seen,url"""
    out = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            out.append({"competitor": r["competitor"].strip(), "platform": r.get("platform", "manual").strip().lower(),
                        "id": r.get("url") or f"manual-{len(out)}", "text": r.get("text", "").strip(),
                        "headline": r.get("headline", "").strip(), "start": r.get("first_seen", "").strip(),
                        "stop": r.get("last_seen", "").strip(), "url": r.get("url", "").strip(), "placements": []})
    return out


def days_running(ad, today):
    try:
        start = dt.date.fromisoformat(ad["start"])
    except ValueError:
        return None
    try:
        stop = dt.date.fromisoformat(ad["stop"]) if ad["stop"] else today
    except ValueError:
        stop = today
    return max((stop - start).days, 0) + 1


def angles_of(text):
    t = " " + text.lower() + " "
    found = []
    for angle, words in ANGLES.items():
        if any(w in t for w in words):
            found.append(angle)
    return found


def hook_of(text):
    first = re.split(r"(?<=[.!?])\s+|\n", text.strip(), maxsplit=1)[0]
    return first[:140]


def cta_of(text):
    t = text.lower()
    return next((w for w in CTA_WORDS if re.search(rf"\b{re.escape(w)}\b", t)), None)


def analyse(ads, competitors, today, proven_days):
    for a in ads:
        a["days"] = days_running(a, today)
        a["active"] = not a["stop"] or a["stop"] >= today.isoformat()
        a["angles"] = angles_of(a["text"])
        a["hook"] = hook_of(a["text"])
        a["cta"] = cta_of(a["text"])
        a["proven"] = bool(a["days"] and a["days"] >= proven_days)

    by_comp = defaultdict(list)
    for a in ads:
        by_comp[a["competitor"]].append(a)

    market = Counter()
    proven_market = Counter()
    for a in ads:
        market.update(a["angles"])
        if a["proven"]:
            proven_market.update(a["angles"])

    comp_summary = {}
    for c in competitors:
        name = c["name"]
        cads = by_comp.get(name, [])
        top = sorted(cads, key=lambda a: (a["days"] or 0), reverse=True)[:3]
        comp_summary[name] = {
            "ads_found": len(cads),
            "active": sum(1 for a in cads if a["active"]),
            "proven": sum(1 for a in cads if a["proven"]),
            "angles": Counter(x for a in cads for x in a["angles"]).most_common(),
            "top_ads": [{k: a[k] for k in ("platform", "days", "hook", "angles", "cta", "url")} for a in top],
        }

    total = len(ads) or 1
    unused = [a for a in ANGLES if market[a] == 0]
    rare = [a for a in ANGLES if 0 < market[a] / total < 0.15]
    return {
        "generated": dt.datetime.now().isoformat(timespec="minutes"),
        "ads_analysed": len(ads),
        "proven_threshold_days": proven_days,
        "market_angles": {a: market[a] for a in ANGLES},
        "proven_angles": {a: proven_market[a] for a in ANGLES},
        "unused_angles": unused,
        "rare_angles": rare,
        "competitors": comp_summary,
        "ads": ads,
    }


def brief_md(r, brand):
    total = r["ads_analysed"] or 1
    lines = [f"# Competitor ad brief{' for ' + brand['name'] if brand else ''}", "",
             f"{r['ads_analysed']} ads analysed, generated {r['generated']}. "
             f"An ad counts as *proven* once it has run {r['proven_threshold_days']}+ days: advertisers rarely keep paying for ads that don't work.", "",
             "## Angles the market uses", "", "| Angle | Share of ads | In proven ads |", "|---|---:|---:|"]
    for a, n in sorted(r["market_angles"].items(), key=lambda x: -x[1]):
        lines.append(f"| {a} | {n / total:.0%} | {r['proven_angles'][a]} |")
    lines += ["", "## Openings", ""]
    if r["unused_angles"]:
        lines.append("**Nobody uses:** " + ", ".join(r["unused_angles"]) + ".")
    if r["rare_angles"]:
        lines.append("**Rarely used (under 15% of ads):** " + ", ".join(r["rare_angles"]) + ".")
    proven = [a for a, n in sorted(r["proven_angles"].items(), key=lambda x: -x[1]) if n][:3]
    if proven:
        lines.append("**Proven, so expect them to work, but you'll look like everyone else:** " + ", ".join(proven) + ".")
    lines += ["", "## By competitor", ""]
    for name, c in r["competitors"].items():
        lines += [f"### {name}", "",
                  f"{c['ads_found']} ads found, {c['active']} active, {c['proven']} proven. "
                  f"Main angles: {', '.join(a for a, _ in c['angles'][:3]) or 'none found'}.", ""]
        for t in c["top_ads"]:
            lines.append(f"- {t['days'] or '?'} days · {t['platform']} · \"{t['hook']}\" · angles: {', '.join(t['angles']) or '—'}"
                         + (f" · [ad]({t['url']})" if t["url"] else ""))
        if not c["top_ads"]:
            lines.append("- No ads found. Check the page ID, or note their ads by hand (US-only ads aren't in the API).")
        lines.append("")
    lines += ["## Rules for using this", "",
              "- Learn the angle, never copy the ad: no competitor copy, images, logos or names in our creative.",
              "- A comparison ad names a rival only with facts we can show, and only where the platform's policy allows it.",
              ""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--competitors", required=True, help="CSV: name,facebook_page_id,domain")
    ap.add_argument("--countries", default="DE,FR,IE,NL", help="Ad Library ad_reached_countries (EU for commercial ads)")
    ap.add_argument("--saved", action="append", default=[], help="saved Ad Library API JSON (repeatable)")
    ap.add_argument("--manual", action="append", default=[], help="hand-noted ads CSV (repeatable)")
    ap.add_argument("--brand", help="brand.json, to title the brief")
    ap.add_argument("--proven-days", type=int, default=30)
    ap.add_argument("--today", help="YYYY-MM-DD (default: today)")
    ap.add_argument("--out", required=True, help="research JSON")
    ap.add_argument("--brief", help="brief Markdown")
    args = ap.parse_args()

    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    with open(args.competitors, newline="", encoding="utf-8-sig") as f:
        competitors = [r for r in csv.DictReader(f) if r.get("name")]
    page_to_name = {c.get("facebook_page_id", "").strip(): c["name"] for c in competitors}

    ads = []
    for path in args.saved:
        data = json.load(open(path, encoding="utf-8"))
        for ad in data.get("data", data if isinstance(data, list) else []):
            name = page_to_name.get(str(ad.get("page_id", "")), ad.get("page_name", "unknown"))
            ads.append(norm_meta(ad, name))
    for path in args.manual:
        ads += read_manual(path)
    if not args.saved:
        token = os.environ.get("META_ACCESS_TOKEN")
        if token:
            for c in competitors:
                pid = c.get("facebook_page_id", "").strip()
                if pid:
                    try:
                        ads += [norm_meta(a, c["name"]) for a in meta_ads_for(pid, args.countries.split(","), token)]
                    except Exception as ex:  # noqa: BLE001 - one bad page shouldn't stop the rest
                        print(f"warning: {c['name']}: {ex}", file=sys.stderr)
        elif not args.manual:
            sys.exit("no ads: set META_ACCESS_TOKEN, or pass --saved / --manual")

    brand = json.load(open(args.brand, encoding="utf-8")) if args.brand else None
    r = analyse(ads, competitors, today, args.proven_days)
    json.dump(r, open(args.out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    msg = f"wrote {args.out}: {r['ads_analysed']} ads, {len(r['unused_angles'])} unused angles"
    if args.brief:
        open(args.brief, "w", encoding="utf-8").write(brief_md(r, brand))
        msg += f"; {args.brief}"
    print(msg)


if __name__ == "__main__":
    main()
