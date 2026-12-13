# Weekly Google Ads + Meta Ads check, run by an agent

**Every Monday an agent reads last week's Google Ads and Meta Ads numbers, flags what's broken or slipping, and checks the change log on GitHub for what was changed before it, so the report answers "what broke, why, and what do we do" in one page. It reads; it never changes an account.**

Built from three years of running Google, Microsoft, Apple Search Ads and Meta at Dentsu and Omnicom (IPG), where checks like these are done by hand every week. Here they're code plus an agent.

| File | What it is |
|---|---|
| [`weekly_ads_check.py`](weekly_ads_check.py) | The check. Python, standard library only |
| [`agent/weekly-ads-check.md`](agent/weekly-ads-check.md) | The agent: a Claude Code subagent that runs the check, investigates, and files the report |
| [`examples/`](examples/) | Synthetic exports with planted problems, a sample change log, and the [report it produced](examples/sample-report.md) |
| [`examples/github-action.yml`](examples/github-action.yml) | Running it on a schedule without anyone at a laptop |

## What it does

```text
Google Ads export ─┐
Meta Ads export  ──┼─► weekly_ads_check.py ─► report.md + flags.json ─► agent investigates ─► GitHub issue for a human
CHANGELOG.md ──────┘    (this week vs last)      HIGH / MEDIUM /           (read-only)           (approves any change,
(local or GitHub)                                OPPORTUNITY / INFO                               which gets logged)
```

```bash
python3 weekly_ads_check.py \
  --google google-ads-daily.csv --meta meta-ads-daily.csv \
  --targets targets.json \
  --github your-org/ads-changelog \
  --out report.md --json flags.json
```

- **Inputs:** the standard *daily, by campaign* reports from Google Ads and Ads Manager, as CSV. It finds the header row and skips Google's title and total rows, and reads either platform's column names and currency formats.
- **Change log:** a `CHANGELOG.md` with one `## YYYY-MM-DD …` entry per change and **What / Campaign / Why / Undo / Check on** lines ([example](examples/CHANGELOG.md)). With `--github owner/repo` it also pulls that repo's recent commits.
- **Exit code 2** when there's a HIGH flag, so a scheduler can page someone.

## The checks, and why each one is there

### Both platforms

| Check | Flags when | Why it matters |
|---|---|---|
| **Pacing** | Week's spend >110% or <85% of plan | Overspend is the problem clients notice first; underspend usually means a campaign is limited, disapproved or not billing |
| **Tracking break** | A day with normal clicks and zero conversions across the account | Almost always a tag, pixel, consent or checkout change, not performance. Those days are then **left out** of CPA and ROAS comparisons, so one broken day doesn't set off false alarms everywhere |
| **Spend stopped** | A campaign spent last week and nothing this week, or nothing in the last 2 days | Disapprovals, a billing failure, an end date or a budget cap. Hours count here |
| **Spend with no conversions** | Spent 2× target CPA with 0 conversions | Wasted spend that a weekly view catches before the month-end report does |
| **CPA / ROAS swing** | CPA up 30%+ or ROAS down 25%+ week on week | Then it splits the move into **CPC** (auction) vs **conversion rate** (site, offer, audience), because the fix is different |
| **CTR / CPC swing** | CTR down 25%+, CPC up 30%+ | Early signs that come before the CPA moves |

Small numbers are ignored (under 10 conversions or 200 clicks a week), because swings at that size are noise.

### Google Ads

- **Budget-limited winners.** If a campaign loses 20%+ impression share to *budget* while beating its CPA or ROAS target, that's an **opportunity**: move budget to it, about 20% at a time so Smart Bidding can adjust. Losing share to *rank* is a quality and bid problem, and more budget won't fix it.
- **Bid strategy changes need time.** After a switch to Target CPA or Target ROAS, or a big target change, Smart Bidding needs about a week of learning. The change-log review marks those changes "too early to judge" instead of blaming them on day 3.

### Meta Ads

- **Creative fatigue.** Frequency rising week on week while CTR falls means the same people are seeing the same ads. Daily exports can't give true 7-day reach (the same people come back day to day), so the check uses average daily frequency and its trend, and tells you to confirm with a 7-day frequency column (about 3 is the usual warning line).
- **CPM jumps.** Auction pressure (seasonal peaks) or an audience that got too narrow.
- **Learning phase.** An ad set needs about 50 optimization events in a week to leave learning, and significant edits (budget, bid, creative, targeting) restart it. Stacked edits are flagged for that reason.

### Conversion lag

Both platforms keep adding conversions for days after the click: Google reports them by click date, and Meta's default attribution window is 7-day click, 1-day view. So the last 3 days always read worse than they'll end up. The report says so, and the tracking-break check skips those days.

## Reviewing the change log

Every flag lists the logged changes from the 7 days before it that could explain it, best match first: changes that name the campaign, then site and tracking changes, then account-wide changes on the same platform. A HIGH flag with no logged change says so: *"If something was changed, it wasn't logged."*

The log itself is also reviewed:

- **Incomplete entries:** no *why*, *undo* or *check-on* date means a change can't be judged or rolled back.
- **Check-on dates that have arrived:** time to write the verdict.
- **Too early to judge:** changes younger than the learning period.
- **Stacked changes:** two or more changes to the same campaign within 14 days, which make it impossible to say which one moved the numbers.

## In the sample run

On [synthetic data](examples/make_synthetic.py) with six problems planted, the [report](examples/sample-report.md) catches all six:

- **Tracking break:** a site-wide break on 10 Dec, traced to the "shipped the new checkout page" entry, which was logged without a why or an undo.
- **Generic - Form builder (Google):** CPA up 45%, traced to the switch to Target CPA on 8 Dec, which was then stacked with a second change on 11 Dec.
- **Search - Competitor alts (Google):** beating target but losing 35% impression share to budget.
- **Prospecting - Video (Meta):** creative fatigue.
- **Retargeting - Cart (Meta):** stopped spending, with nothing logged.

The two healthy control campaigns raise no flags.

## Limits

- **Exports, not APIs.** Pulling the data automatically needs the Google Ads API (developer token) and the Meta Marketing API (system-user token). The agent spec shows where they plug in; until then, scheduled email reports or a manual export do the job.
- **Week on week only.** It doesn't adjust for seasonality or compare with the same week last year.
- **The causes are leads, not proof.** A logged change before a drop is a suspect, not a verdict; the agent checks before blaming it.
- **Tested on synthetic data only so far.** No real account's numbers are in this repo.
