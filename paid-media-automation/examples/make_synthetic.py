#!/usr/bin/env python3
"""Make SYNTHETIC Google Ads and Meta Ads exports with known problems planted in them.

No real account, client or brand is behind these numbers. They exist to prove each
check in weekly_ads_check.py fires when it should, and stays quiet when it shouldn't.

Planted, for the week of 7–13 Dec 2026 against 30 Nov–6 Dec:
  Google  Generic - Form builder      CPA up ~50% after a logged bid-strategy change (8 Dec)
  Google  Search - Competitor alts    beating target CPA but losing ~35% impression share to budget
  Both    every campaign              zero conversions on 10 Dec (site-wide tracking break)
  Meta    Prospecting - Video         frequency climbing week on week, CTR falling
  Meta    Retargeting - Cart          stops spending on 12 Dec (not logged)
  Google  Brand - Search, Meta Advantage+ shopping: healthy controls
"""
import csv
import datetime as dt
import os
import random

random.seed(7)
HERE = os.path.dirname(os.path.abspath(__file__))
START = dt.date(2026, 11, 30)
DAYS = [START + dt.timedelta(days=i) for i in range(14)]
BREAK = dt.date(2026, 12, 10)
THIS_WEEK = dt.date(2026, 12, 7)


def jitter(x, pct=0.08):
    return x * random.uniform(1 - pct, 1 + pct)


def google():
    camps = {
        #                               cost/day  cpc   ctr    cvr    aov
        "Brand - Search":              (4000,     12,   0.18,  0.12,  2400),
        "Generic - Form builder":      (8000,     40,   0.045, 0.040, 2600),
        "Search - Competitor alts":    (4500,     35,   0.06,  0.055, 2500),
    }
    rows = []
    for d in DAYS:
        for name, (cost, cpc, ctr, cvr, aov) in camps.items():
            c, k, t, v = cost, cpc, ctr, cvr
            lost_budget = 0.05
            if name == "Generic - Form builder" and d >= dt.date(2026, 12, 8):
                k, v = cpc * 1.15, cvr * 0.75          # tCPA too tight: pricier clicks, worse ones
            if name == "Search - Competitor alts":
                lost_budget = 0.35
            spend = jitter(c)
            clicks = spend / jitter(k, 0.05)
            impr = clicks / jitter(t, 0.05)
            conv = 0 if d == BREAK else round(clicks * jitter(v, 0.15))
            rows.append([d.isoformat(), name, f"{spend:,.2f}", f"{impr:,.0f}", f"{clicks:,.0f}",
                         f"{conv:.2f}", f"{conv * jitter(aov):,.2f}",
                         f"{jitter(0.62 if name != 'Brand - Search' else 0.94, 0.03):.2%}",
                         f"{jitter(lost_budget, 0.1):.2%}", f"{jitter(0.2, 0.1):.2%}"])
    path = os.path.join(HERE, "google-ads-daily.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Campaign report (SYNTHETIC DATA)"])
        w.writerow([f"{DAYS[0]:%B %-d, %Y} - {DAYS[-1]:%B %-d, %Y}"])
        w.writerow(["Day", "Campaign", "Cost", "Impr.", "Clicks", "Conversions", "Conv. value",
                    "Search impr. share", "Search lost IS (budget)", "Search lost IS (rank)"])
        w.writerows(rows)
        w.writerow(["Total: Account", "--", "", "", "", "", "", "", "", ""])
    return path


def meta():
    camps = {
        #                                cost/day  cpm   ctr     cvr    reach/day
        "Prospecting - Video":          (5500,     180,  0.011,  0.030, 40000),
        "Retargeting - Cart":           (2500,     320,  0.016,  0.070, 9000),
        "Advantage+ shopping":          (4000,     210,  0.013,  0.035, 15000),
    }
    rows = []
    for i, d in enumerate(DAYS):
        for name, (cost, cpm, ctr, cvr, reach) in camps.items():
            spend, m, t, freq = jitter(cost), cpm, ctr, 1.15
            if name == "Prospecting - Video":
                freq = 1.15 + 0.06 * i           # same audience, seen more and more
                t = ctr * (1 - 0.035 * i)        # and clicking less
            if name == "Retargeting - Cart" and d >= dt.date(2026, 12, 12):
                spend = 0
            impr = spend / jitter(m, 0.05) * 1000
            clicks = impr * jitter(t, 0.05)
            conv = 0 if d == BREAK else round(clicks * jitter(cvr, 0.15))
            r = min(impr / freq, jitter(reach)) if impr else 0
            rows.append([d.isoformat(), name, f"{spend:.2f}", f"{impr:.0f}", f"{r:.0f}",
                         f"{(impr / r) if r else 0:.2f}", f"{clicks:.0f}", f"{conv}",
                         f"{conv * jitter(2300):.2f}"])
    path = os.path.join(HERE, "meta-ads-daily.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Day", "Campaign name", "Amount spent (INR)", "Impressions", "Reach", "Frequency",
                    "Link clicks", "Results", "Purchases conversion value"])
        w.writerows(rows)
    return path


if __name__ == "__main__":
    print(google())
    print(meta())
