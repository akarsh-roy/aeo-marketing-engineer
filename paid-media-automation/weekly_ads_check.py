#!/usr/bin/env python3
"""Weekly Google Ads + Meta Ads check.

Reads the standard daily campaign exports from Google Ads and Meta Ads Manager,
compares this week with last week, flags problems, and lines each flag up with
the changes logged in a CHANGELOG.md (a local file or a GitHub repo), so the
question "what changed before this broke?" is answered in the same report.

It only reads. It never changes a bid, budget or status.

Usage:
  python3 weekly_ads_check.py --google google.csv --meta meta.csv \
      --targets targets.json --changelog CHANGELOG.md --out report.md
  python3 weekly_ads_check.py ... --github owner/repo          # changelog + commits from GitHub

Exit code: 2 if any HIGH flag, else 0 (so a scheduler can alert on it).
Python 3.9+, standard library only.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from collections import defaultdict

VERSION = "1.0"

# ---------------------------------------------------------------- column names
# Export headers differ by platform, language setting and currency. Each
# canonical field lists the headers it accepts, most specific first.
ALIASES = {
    "date": ["day", "date", "reporting starts"],
    "campaign": ["campaign", "campaign name"],
    "cost": ["cost", "amount spent", "spend"],
    "impressions": ["impr.", "impressions"],
    "clicks": ["link clicks", "clicks"],
    "conversions": ["conversions", "results", "purchases", "leads"],
    "value": ["conv. value", "conversion value", "purchases conversion value", "website purchases conversion value"],
    "reach": ["reach"],
    "frequency": ["frequency"],
    "search_is": ["search impr. share"],
    "lost_is_budget": ["search lost is (budget)"],
    "lost_is_rank": ["search lost is (rank)"],
}

DEFAULT_THRESHOLDS = {
    "pacing_over": 1.10,          # spent >110% of the planned week
    "pacing_under": 0.85,         # spent <85% of the planned week
    "cpa_up": 0.30,               # CPA up 30%+ week on week
    "roas_down": 0.25,            # ROAS down 25%+
    "ctr_down": 0.25,             # CTR down 25%+
    "cpc_up": 0.30,               # CPC up 30%+
    "cpm_up": 0.30,               # CPM up 30%+
    "min_conversions": 10,        # below this, CPA/ROAS swings are noise
    "min_clicks": 200,            # below this, CTR/CPC swings are noise
    "zero_conv_cpa_multiple": 2.0,  # spent 2x target CPA with 0 conversions
    "lost_is_budget": 0.20,       # Google: 20%+ impression share lost to budget
    "meta_daily_frequency": 1.6,  # Meta: average daily frequency (daily exports can't give 7-day reach)
    "meta_frequency_up": 0.25,    # Meta: or frequency up 25%+ week on week
    "conversion_lag_days": 3,     # the last N days are still collecting conversions
    "learning_days": 7,           # a change younger than this is too early to judge
}


def num(s):
    """'₹1,234.50' -> 1234.5, '45.2%' -> 0.452, '< 10%' -> 0.1, '--' -> None."""
    if s is None:
        return None
    s = str(s).strip()
    if s in ("", "--", "-", " --"):
        return None
    pct = s.endswith("%")
    s = re.sub(r"[^0-9.\-]", "", s)
    if s in ("", "-", "."):
        return None
    v = float(s)
    return v / 100 if pct else v


def parse_date(s):
    s = s.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%b %d, %Y", "%a, %b %d, %Y", "%d %b %Y"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"unrecognised date: {s!r}")


def read_export(path, platform):
    """Read a daily campaign export. Skips Google's title rows and total rows."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    header_i = None
    for i, r in enumerate(rows[:15]):
        low = [c.strip().lower() for c in r]
        if any(c in ALIASES["date"] for c in low) and any(c in ALIASES["campaign"] for c in low):
            header_i = i
            break
    if header_i is None:
        sys.exit(f"{path}: no header row with a date and a campaign column")
    header = [c.strip().lower() for c in rows[header_i]]

    col = {}
    for field, names in ALIASES.items():
        for name in names:
            hit = next((i for i, h in enumerate(header) if h == name or h.startswith(name + " (")), None)
            if hit is not None:
                col[field] = hit
                break
    for need in ("date", "campaign", "cost", "impressions", "clicks", "conversions"):
        if need not in col:
            sys.exit(f"{path}: missing a '{need}' column (have: {', '.join(header)})")

    out = []
    for r in rows[header_i + 1:]:
        if len(r) <= max(col.values()):
            continue
        camp = r[col["campaign"]].strip()
        if not camp or camp.lower().startswith("total"):
            continue
        try:
            day = parse_date(r[col["date"]])
        except ValueError:
            continue
        rec = {"platform": platform, "date": day, "campaign": camp}
        for field, i in col.items():
            if field not in ("date", "campaign"):
                rec[field] = num(r[i])
        out.append(rec)
    return out


# ---------------------------------------------------------------- aggregation
def agg(rows):
    t = defaultdict(float)
    freq_w = 0.0
    for r in rows:
        for k in ("cost", "impressions", "clicks", "conversions", "value", "reach"):
            if r.get(k) is not None:
                t[k] += r[k]
        if r.get("frequency") is not None and r.get("impressions"):
            freq_w += r["frequency"] * r["impressions"]
    t = dict(t)
    imp, clk, conv, cost = (t.get(k, 0) for k in ("impressions", "clicks", "conversions", "cost"))
    t["ctr"] = clk / imp if imp else None
    t["cpc"] = cost / clk if clk else None
    t["cpm"] = cost / imp * 1000 if imp else None
    t["cpa"] = cost / conv if conv else None
    t["roas"] = t["value"] / cost if cost and t.get("value") else None
    # Daily reach can't be added up into weekly reach (the same people recur), so
    # impressions / summed daily reach is the average DAILY frequency, not 7-day frequency.
    t["frequency"] = (imp / t["reach"]) if t.get("reach") else (freq_w / imp if imp and freq_w else None)
    vals = {k: [r[k] for r in rows if r.get(k) is not None] for k in ("search_is", "lost_is_budget", "lost_is_rank")}
    for k, v in vals.items():
        t[k] = sum(v) / len(v) if v else None
    return t


def change(new, old):
    if new is None or old in (None, 0):
        return None
    return new / old - 1


def pct(x, signed=True):
    if x is None:
        return "n/a"
    return f"{x:+.0%}" if signed else f"{x:.0%}"


def fmt(x, pattern):
    return "n/a" if x is None else pattern.format(x)


def money(x, cur):
    return "n/a" if x is None else f"{cur} {x:,.0f}"


# ---------------------------------------------------------------- changelog
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")
FIELD_RE = re.compile(r"\*\*(What|Why|Undo|Check on|Status|Evidence|Platform|Campaign)s?:?\*\*:?\s*(.*)", re.I)


def parse_changelog(text, source):
    """Entries start at a '## ' heading that contains a YYYY-MM-DD date."""
    entries, cur = [], None
    for line in text.splitlines():
        if line.startswith("## "):
            m = DATE_RE.search(line)
            if m:
                cur = {"date": dt.date.fromisoformat(m.group(1)), "title": line[3:].strip(),
                       "fields": {}, "text": line, "source": source}
                entries.append(cur)
                continue
            cur = None
        elif cur is not None:
            cur["text"] += "\n" + line
            m = FIELD_RE.search(line)
            if m:
                cur["fields"][m.group(1).lower()] = m.group(2).strip()
    for e in entries:
        co = e["fields"].get("check on", "")
        m = DATE_RE.search(co)
        e["check_on"] = dt.date.fromisoformat(m.group(1)) if m else None
    return entries


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": f"weekly-ads-check/{VERSION}",
                                               "Accept": "application/vnd.github+json"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok and "api.github.com" in url:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8")


def github_changes(repo, path, since):
    """CHANGELOG.md entries plus commit messages since `since` from a GitHub repo."""
    entries = []
    try:
        entries += parse_changelog(fetch(f"https://raw.githubusercontent.com/{repo}/HEAD/{path}"),
                                   f"github:{repo}/{path}")
    except Exception as ex:  # noqa: BLE001 - report and carry on with commits
        print(f"warning: could not read {repo}/{path}: {ex}", file=sys.stderr)
    try:
        commits = json.loads(fetch(f"https://api.github.com/repos/{repo}/commits?since={since}T00:00:00Z&per_page=100"))
        for c in commits:
            msg = c["commit"]["message"].splitlines()[0]
            day = dt.date.fromisoformat(c["commit"]["author"]["date"][:10])
            entries.append({"date": day, "title": f"commit {c['sha'][:7]}: {msg}", "fields": {},
                            "text": c["commit"]["message"], "source": f"github:{repo}", "check_on": None,
                            "commit": True})
    except Exception as ex:  # noqa: BLE001
        print(f"warning: could not read commits of {repo}: {ex}", file=sys.stderr)
    return entries


PLATFORM_WORDS = {
    "google": ["google", "pmax", "performance max", "search campaign", "sa360", "tcpa", "troas", "smart bidding"],
    "meta": ["meta", "facebook", "instagram", "advantage+", "ads manager", "pixel", "capi"],
}


SITE_WORDS = ("tracking", "gtm", "tag manager", "pixel", "conversions api", "checkout", "landing page",
              "website", "site", "deploy", "shipped", "consent", "cookie")


def related(entry, platform, campaign):
    """Why a logged change could explain a flag, or None if it couldn't."""
    t = entry["text"].lower()
    other = "meta" if platform == "google" else "google"
    this_platform = any(w in t for w in PLATFORM_WORDS.get(platform, []))
    other_platform = any(w in t for w in PLATFORM_WORDS.get(other, []))
    logged_campaign = entry["fields"].get("campaign", "").lower()
    if campaign and campaign.lower() in t:
        return "names this campaign"
    if not this_platform and not other_platform and any(w in t for w in SITE_WORDS):
        return "site or tracking change"
    if this_platform and not campaign:
        return f"{platform.title()} change"
    if this_platform and campaign and not logged_campaign:
        return f"account-wide {platform.title()} change"
    return None


# ---------------------------------------------------------------- checks
class Flag:
    ORDER = {"HIGH": 0, "MEDIUM": 1, "OPPORTUNITY": 2, "INFO": 3}

    def __init__(self, level, platform, campaign, title, detail, action):
        self.level, self.platform, self.campaign = level, platform, campaign
        self.title, self.detail, self.action = title, detail, action
        self.causes = []


def check(rows, platform, targets, th, this_wk, last_wk, week_end, cur):
    flags = []
    ptarget = targets.get(platform, {})
    by_camp = defaultdict(list)
    for r in rows:
        by_camp[r["campaign"]].append(r)

    # Account pacing against the planned week.
    plan = ptarget.get("weekly_budget")
    spent = sum(r["cost"] or 0 for r in rows if this_wk[0] <= r["date"] <= this_wk[1])
    if plan:
        ratio = spent / plan
        if ratio > th["pacing_over"]:
            flags.append(Flag("HIGH", platform, None, f"Overspent the week: {pct(ratio, False)} of plan",
                              f"Spent {money(spent, cur)} against a plan of {money(plan, cur)}.",
                              "Check budget changes, shared budgets and automated rules; cap daily budgets for the rest of the month."))
        elif ratio < th["pacing_under"]:
            flags.append(Flag("MEDIUM", platform, None, f"Underspent the week: {pct(ratio, False)} of plan",
                              f"Spent {money(spent, cur)} against a plan of {money(plan, cur)}.",
                              "Look for paused or limited campaigns, disapprovals, a target CPA/ROAS set too tight, or a payment issue."))

    # Site-wide tracking break: a day with normal clicks and no conversions on any campaign.
    daily = defaultdict(lambda: {"clicks": 0, "conv": 0})
    for r in rows:
        daily[r["date"]]["clicks"] += r["clicks"] or 0
        daily[r["date"]]["conv"] += r["conversions"] or 0
    settled_until = week_end - dt.timedelta(days=th["conversion_lag_days"])
    days = sorted(d for d in daily if this_wk[0] - dt.timedelta(days=7) <= d <= week_end)
    avg_conv = sum(daily[d]["conv"] for d in days) / len(days) if days else 0
    avg_clicks = sum(daily[d]["clicks"] for d in days) / len(days) if days else 0
    broken = set()
    for d in days:
        if d > settled_until:
            continue
        if avg_conv >= 3 and daily[d]["conv"] == 0 and daily[d]["clicks"] >= 0.5 * avg_clicks:
            broken.add(d)
            if d < this_wk[0]:
                continue
            flags.append(Flag("HIGH", platform, None, f"Possible tracking break on {d:%a %d %b}",
                              f"{daily[d]['clicks']:,.0f} clicks and 0 conversions, against {avg_conv:.1f} conversions on an average day.",
                              "Test the conversion tag / pixel and Conversions API on the live site now; check what was deployed that day."))

    if broken:
        flags.append(Flag("INFO", platform, None, "Broken-tracking days left out of CPA and ROAS comparisons",
                          "Left out: " + ", ".join(f"{d:%d %b}" for d in sorted(broken)) + " (spend and conversions both).",
                          "Once tracking is fixed, check whether those conversions were recovered (offline import, CAPI backfill)."))

    for camp, crow in sorted(by_camp.items()):
        ctarget = {**ptarget, **ptarget.get("campaigns", {}).get(camp, {})}
        a = agg([r for r in crow if this_wk[0] <= r["date"] <= this_wk[1]])
        b = agg([r for r in crow if last_wk[0] <= r["date"] <= last_wk[1]])
        # Same numbers without broken-tracking days, for CPA / ROAS judgements.
        ac = agg([r for r in crow if this_wk[0] <= r["date"] <= this_wk[1] and r["date"] not in broken])
        bc = agg([r for r in crow if last_wk[0] <= r["date"] <= last_wk[1] and r["date"] not in broken])
        if not a.get("cost"):
            if b.get("cost"):
                flags.append(Flag("HIGH", platform, camp, "Stopped spending",
                                  f"Spent {money(b['cost'], cur)} last week, nothing this week.",
                                  "Check status, disapprovals, billing and end dates. If it was paused on purpose, log it."))
            continue

        # Stopped in the last two days after spending earlier in the week.
        last2 = [r for r in crow if r["date"] > week_end - dt.timedelta(days=2)]
        if last2 and sum(r["cost"] or 0 for r in last2) == 0 and a["cost"] > 0:
            flags.append(Flag("HIGH", platform, camp, "Spend dropped to zero in the last 2 days",
                              f"Spent {money(a['cost'], cur)} earlier in the week.",
                              "Check for disapproved ads, a hit budget cap, a billing failure or an end date."))

        tcpa = ctarget.get("target_cpa")
        troas = ctarget.get("target_roas")
        conv = a.get("conversions", 0)

        if tcpa and conv == 0 and not broken and a["cost"] >= th["zero_conv_cpa_multiple"] * tcpa:
            flags.append(Flag("HIGH", platform, camp, "Spending with no conversions",
                              f"{money(a['cost'], cur)} spent this week ({a['cost'] / tcpa:.1f}x the {money(tcpa, cur)} target CPA), 0 conversions.",
                              "Check search terms / placements and the landing page; cut bids or pause until the cause is found."))

        enough_conv = ac.get("conversions", 0) >= th["min_conversions"] and bc.get("conversions", 0) >= th["min_conversions"]
        cpa_ch = change(ac.get("cpa"), bc.get("cpa"))
        if enough_conv and cpa_ch is not None and cpa_ch >= th["cpa_up"]:
            over = f", {ac['cpa'] / tcpa - 1:+.0%} vs target" if tcpa else ""
            excl = " (broken-tracking days left out)" if broken else ""
            flags.append(Flag("HIGH" if tcpa and ac["cpa"] > tcpa * 1.2 else "MEDIUM", platform, camp,
                              f"CPA up {pct(cpa_ch)} week on week",
                              f"CPA {money(bc['cpa'], cur)} -> {money(ac['cpa'], cur)}{over}; conversions {bc['conversions']:.0f} -> {ac['conversions']:.0f}{excl}. "
                              f"CPC {pct(change(ac.get('cpc'), bc.get('cpc')))}, conversion rate {pct(change(ac['conversions'] / ac['clicks'] if ac.get('clicks') else None, bc['conversions'] / bc['clicks'] if bc.get('clicks') else None))}.",
                              "Split the change: is it CPC (auction) or conversion rate (site, offer, audience)? See the metrics below."))
        roas_ch = change(ac.get("roas"), bc.get("roas"))
        if enough_conv and roas_ch is not None and roas_ch <= -th["roas_down"]:
            under = f", target {troas:.1f}x" if troas else ""
            flags.append(Flag("HIGH" if troas and ac["roas"] < troas * 0.8 else "MEDIUM", platform, camp,
                              f"ROAS down {pct(roas_ch)} week on week",
                              f"ROAS {bc['roas']:.2f}x -> {ac['roas']:.2f}x{under}.",
                              "Check average order value and product mix as well as volume; a feed or price change often shows here first."))

        enough_clicks = a.get("clicks", 0) >= th["min_clicks"] and b.get("clicks", 0) >= th["min_clicks"]
        ctr_ch, cpc_ch, cpm_ch = change(a["ctr"], b.get("ctr")), change(a["cpc"], b.get("cpc")), change(a["cpm"], b.get("cpm"))
        if enough_clicks and ctr_ch is not None and ctr_ch <= -th["ctr_down"]:
            flags.append(Flag("MEDIUM", platform, camp, f"CTR down {pct(ctr_ch)}",
                              f"CTR {b['ctr']:.2%} -> {a['ctr']:.2%}.",
                              "Google: check search terms, ad strength and new competitors in Auction insights. Meta: creative fatigue or a broader audience."))
        if enough_clicks and cpc_ch is not None and cpc_ch >= th["cpc_up"]:
            flags.append(Flag("MEDIUM", platform, camp, f"CPC up {pct(cpc_ch)}",
                              f"CPC {money(b['cpc'], cur)} -> {money(a['cpc'], cur)}.",
                              "Check Auction insights (Google) or CPM trend (Meta), and any bid strategy or target change."))
        if platform == "meta" and cpm_ch is not None and cpm_ch >= th["cpm_up"] and a.get("impressions", 0) > 10000:
            flags.append(Flag("MEDIUM", platform, camp, f"CPM up {pct(cpm_ch)}",
                              f"CPM {money(b['cpm'], cur)} -> {money(a['cpm'], cur)}.",
                              "Seasonal auction pressure or a narrower audience; check audience size and placements."))

        freq_ch = change(a.get("frequency"), b.get("frequency"))
        if platform == "meta" and a.get("frequency") and (
                a["frequency"] > th["meta_daily_frequency"] or (freq_ch or 0) >= th["meta_frequency_up"]):
            lvl = "HIGH" if ctr_ch is not None and ctr_ch <= -th["ctr_down"] else "MEDIUM"
            flags.append(Flag(lvl, platform, camp,
                              f"Average daily frequency {a['frequency']:.2f} ({pct(freq_ch)} week on week)",
                              "The same people are seeing the ads more often" + (", and CTR is falling: creative fatigue." if lvl == "HIGH" else "."),
                              "Rotate in new creative or widen the audience; exclude recent converters from prospecting. "
                              "Confirm with a 7-day frequency column in Ads Manager (above about 3 is the usual warning line)."))

        if platform == "google" and a.get("lost_is_budget") and a["lost_is_budget"] >= th["lost_is_budget"]:
            good = tcpa and ac.get("cpa") and ac["cpa"] <= tcpa
            good = good or (troas and ac.get("roas") and ac["roas"] >= troas)
            if good:
                flags.append(Flag("OPPORTUNITY", platform, camp, f"Budget-limited while beating target ({pct(a['lost_is_budget'], False)} impression share lost to budget)",
                                  f"CPA {money(ac.get('cpa'), cur)} against target {money(tcpa, cur)}." if tcpa else f"ROAS {ac['roas']:.2f}x against target {troas:.1f}x.",
                                  "Move budget here from campaigns above target, in steps of about 20% so Smart Bidding can adjust."))
            else:
                flags.append(Flag("INFO", platform, camp, f"{pct(a['lost_is_budget'], False)} impression share lost to budget",
                                  "Not beating target, so more budget isn't the fix.", "Fix efficiency first, then revisit budget."))

    return flags


def review_changelog(entries, week_start, week_end, th):
    """Hygiene of the change log itself."""
    notes = []
    for e in entries:
        if e.get("commit"):
            continue
        missing = [f for f in ("why", "undo", "check on") if f not in e["fields"]]
        if week_start - dt.timedelta(days=7) <= e["date"] <= week_end and missing:
            notes.append(("MEDIUM", e, f"Logged without {', '.join(missing)}",
                          "Add them, or the change can't be judged or rolled back."))
        if e["check_on"] and week_start - dt.timedelta(days=28) <= e["check_on"] <= week_end:
            notes.append(("INFO", e, f"Check-on date {e['check_on']:%d %b} has arrived",
                          "Compare before and after for the campaigns it touched, and write the verdict in the log."))
        if week_end - e["date"] < dt.timedelta(days=th["learning_days"]):
            notes.append(("INFO", e, "Too early to judge",
                          f"Made {(week_end - e['date']).days} days ago; bidding and Meta delivery need about {th['learning_days']} days (and ~50 conversions on Meta) to settle."))
    # Stacked changes on the same campaign.
    recent = [e for e in entries if week_end - e["date"] <= dt.timedelta(days=14) and not e.get("commit")]
    names = defaultdict(list)
    for e in recent:
        for c in re.split(r"[;,]", e["fields"].get("campaign", "")):
            if c.strip():
                names[c.strip().lower()].append(e)
    for c, es in names.items():
        if len(es) > 1:
            notes.append(("MEDIUM", es[-1], f"{len(es)} changes to '{c}' within 14 days",
                          "Stacked changes make it impossible to say which one moved the numbers; space them out."))
    return notes


# ---------------------------------------------------------------- report
def week_table(rows, platform, this_wk, last_wk, cur):
    camps = sorted({r["campaign"] for r in rows})
    lines = ["| Campaign | Spend | Δ | Conv. | CPA | Δ | CTR | Δ |" + (" ROAS |" if any(r.get("value") for r in rows) else ""),
             "|---|---:|---:|---:|---:|---:|---:|---:|" + ("---:|" if any(r.get("value") for r in rows) else "")]
    for c in camps + ["All campaigns"]:
        sel = rows if c == "All campaigns" else [r for r in rows if r["campaign"] == c]
        a = agg([r for r in sel if this_wk[0] <= r["date"] <= this_wk[1]])
        b = agg([r for r in sel if last_wk[0] <= r["date"] <= last_wk[1]])
        name = f"**{c}**" if c == "All campaigns" else c
        line = (f"| {name} | {money(a.get('cost'), cur)} | {pct(change(a.get('cost'), b.get('cost')))} | "
                f"{a.get('conversions', 0):,.0f} | {money(a.get('cpa'), cur)} | {pct(change(a.get('cpa'), b.get('cpa')))} | "
                f"{fmt(a.get('ctr'), '{:.2%}')} | {pct(change(a.get('ctr'), b.get('ctr')))} |")
        if any(r.get("value") for r in rows):
            line += f" {fmt(a.get('roas'), '{:.2f}x')} |"
        lines.append(line)
    return "\n".join(lines)


def render(data, flags, notes, this_wk, last_wk, week_end, cur, th, sources):
    out = [f"# Weekly ads check: week ending {week_end:%a %d %b %Y}", "",
           f"This week {this_wk[0]:%d %b}–{this_wk[1]:%d %b} vs last week {last_wk[0]:%d %b}–{last_wk[1]:%d %b}. "
           f"Generated {dt.datetime.now():%Y-%m-%d %H:%M} by weekly_ads_check.py {VERSION}. Read-only: nothing was changed in any account.", ""]
    counts = defaultdict(int)
    for f in flags:
        counts[f.level] += 1
    out += ["## Summary", "",
            f"**{counts['HIGH']} high**, {counts['MEDIUM']} medium, {counts['OPPORTUNITY']} opportunit{'y' if counts['OPPORTUNITY'] == 1 else 'ies'}, "
            f"{len(notes)} change-log notes.", ""]
    if counts["HIGH"]:
        out.append("Fix first:")
        for f in sorted(flags, key=lambda f: Flag.ORDER[f.level]):
            if f.level == "HIGH":
                out.append(f"- **{f.platform.title()}{' · ' + f.campaign if f.campaign else ''}:** {f.title}")
        out.append("")
    out.append(f"_The last {th['conversion_lag_days']} days are still collecting conversions (click-date reporting and attribution windows), "
               "so this week's CPA reads slightly high until they settle._")
    out.append("")

    for platform in ("google", "meta"):
        if platform not in data:
            continue
        label = "Google Ads" if platform == "google" else "Meta Ads"
        out += [f"## {label}", "", week_table(data[platform], platform, this_wk, last_wk, cur), ""]
        pf = sorted([f for f in flags if f.platform == platform], key=lambda f: Flag.ORDER[f.level])
        if not pf:
            out += ["No flags.", ""]
        for f in pf:
            where = f" · {f.campaign}" if f.campaign else " · account"
            out += [f"### {f.level}{where}: {f.title}", "", f.detail, "", f"**Next step:** {f.action}", ""]
            if f.causes:
                out.append("**Logged changes before this (possible causes):**")
                for e, why in f.causes:
                    out.append(f"- {e['date']:%d %b} ({why}): {e['title']}")
                out.append("")
            elif f.level in ("HIGH", "MEDIUM"):
                out += ["**Logged changes before this:** none found. If something was changed, it wasn't logged.", ""]

    out += ["## Change log review", "", f"Sources: {', '.join(sources) or 'none given'}.", ""]
    if not notes:
        out += ["Nothing to note.", ""]
    for lvl, e, title, action in notes:
        out.append(f"- **{lvl}** · {e['date']:%d %b} · {e['title']}: {title}. {action}")
    out += ["", "---", "", "Thresholds used: " + ", ".join(f"{k}={v}" for k, v in th.items()), ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--google", help="Google Ads daily campaign report (CSV)")
    ap.add_argument("--meta", help="Meta Ads Manager daily campaign report (CSV)")
    ap.add_argument("--targets", help="JSON: weekly budgets, target CPA/ROAS, threshold overrides")
    ap.add_argument("--changelog", action="append", default=[], help="local CHANGELOG.md (repeatable)")
    ap.add_argument("--github", action="append", default=[], help="owner/repo[:path/to/CHANGELOG.md] (repeatable)")
    ap.add_argument("--week-ending", help="YYYY-MM-DD; default: last date in the data")
    ap.add_argument("--currency", default=None)
    ap.add_argument("--out", help="write the Markdown report here (default: print)")
    ap.add_argument("--json", help="also write flags as JSON here")
    args = ap.parse_args()
    if not args.google and not args.meta:
        ap.error("give --google and/or --meta")

    targets = json.load(open(args.targets)) if args.targets else {}
    th = {**DEFAULT_THRESHOLDS, **targets.get("thresholds", {})}
    cur = args.currency or targets.get("currency", "")

    data = {}
    if args.google:
        data["google"] = read_export(args.google, "google")
    if args.meta:
        data["meta"] = read_export(args.meta, "meta")
    all_dates = [r["date"] for rows in data.values() for r in rows]
    if not all_dates:
        sys.exit("no rows read")
    week_end = dt.date.fromisoformat(args.week_ending) if args.week_ending else max(all_dates)
    this_wk = (week_end - dt.timedelta(days=6), week_end)
    last_wk = (week_end - dt.timedelta(days=13), week_end - dt.timedelta(days=7))

    entries, sources = [], []
    for p in args.changelog:
        entries += parse_changelog(open(p, encoding="utf-8").read(), p)
        sources.append(p)
    for g in args.github:
        repo, _, path = g.partition(":")
        entries += github_changes(repo, path or "CHANGELOG.md", (this_wk[0] - dt.timedelta(days=14)).isoformat())
        sources.append(f"github.com/{repo}")

    flags = []
    for platform, rows in data.items():
        flags += check(rows, platform, targets, th, this_wk, last_wk, week_end, cur)
    window_start = this_wk[0] - dt.timedelta(days=7)
    for f in flags:
        for e in entries:
            if window_start <= e["date"] <= week_end:
                why = related(e, f.platform, f.campaign)
                if why:
                    f.causes.append((e, why))
        rank = {"names this campaign": 0, "site or tracking change": 1}
        f.causes.sort(key=lambda x: (rank.get(x[1], 2), x[0]["date"]))
    notes = review_changelog(entries, this_wk[0], week_end, th)

    report = render(data, flags, notes, this_wk, last_wk, week_end, cur, th, sources)
    if args.out:
        open(args.out, "w", encoding="utf-8").write(report)
        print(f"wrote {args.out}: " + ", ".join(f"{sum(1 for f in flags if f.level == l)} {l.lower()}" for l in Flag.ORDER))
    else:
        print(report)
    if args.json:
        json.dump([{"level": f.level, "platform": f.platform, "campaign": f.campaign, "title": f.title,
                    "detail": f.detail, "next_step": f.action,
                    "possible_causes": [{"date": e["date"].isoformat(), "entry": e["title"], "why": w} for e, w in f.causes]}
                   for f in flags], open(args.json, "w"), indent=2)
    sys.exit(2 if any(f.level == "HIGH" for f in flags) else 0)


if __name__ == "__main__":
    main()
