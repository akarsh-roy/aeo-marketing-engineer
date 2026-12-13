# Weekly ads check: week ending Sun 13 Dec 2026

This week 07 Dec–13 Dec vs last week 30 Nov–06 Dec. Generated 2026-12-13 21:38 by weekly_ads_check.py 1.0. Read-only: nothing was changed in any account.

## Summary

**5 high**, 5 medium, 1 opportunity, 6 change-log notes.

Fix first:
- **Google:** Possible tracking break on Thu 10 Dec
- **Google · Generic - Form builder:** CPA up +45% week on week
- **Meta:** Possible tracking break on Thu 10 Dec
- **Meta · Prospecting - Video:** Average daily frequency 1.74 (+32% week on week)
- **Meta · Retargeting - Cart:** Spend dropped to zero in the last 2 days

_The last 3 days are still collecting conversions (click-date reporting and attribution windows), so this week's CPA reads slightly high until they settle._

## Google Ads

| Campaign | Spend | Δ | Conv. | CPA | Δ | CTR | Δ | ROAS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Brand - Search | INR 27,573 | -1% | 250 | INR 110 | +4% | 18.12% | +0% | 22.37x |
| Generic - Form builder | INR 54,853 | +2% | 31 | INR 1,769 | +71% | 4.47% | +2% | 1.48x |
| Search - Competitor alts | INR 31,786 | +0% | 44 | INR 722 | +14% | 6.09% | +1% | 3.58x |
| **All campaigns** | INR 114,212 | +1% | 325 | INR 351 | +13% | 8.08% | +4% | 7.11x |

### HIGH · account: Possible tracking break on Thu 10 Dec

642 clicks and 0 conversions, against 49.2 conversions on an average day.

**Next step:** Test the conversion tag / pixel and Conversions API on the live site now; check what was deployed that day.

**Logged changes before this (possible causes):**
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer
- 08 Dec (Google change): 2026-12-08 10:00 IST · Google Ads · agent: bid-manager, approved by Akarsh
- 11 Dec (Google change): 2026-12-11 16:05 IST · Google Ads · agent: bid-manager, approved by Akarsh

### HIGH · Generic - Form builder: CPA up +45% week on week

CPA INR 1,034 -> INR 1,495, +66% vs target; conversions 52 -> 31 (broken-tracking days left out). CPC +14%, conversion rate -21%.

**Next step:** Split the change: is it CPC (auction) or conversion rate (site, offer, audience)? See the metrics below.

**Logged changes before this (possible causes):**
- 08 Dec (names this campaign): 2026-12-08 10:00 IST · Google Ads · agent: bid-manager, approved by Akarsh
- 11 Dec (names this campaign): 2026-12-11 16:05 IST · Google Ads · agent: bid-manager, approved by Akarsh
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer

### MEDIUM · Generic - Form builder: ROAS down -30% week on week

ROAS 2.49x -> 1.75x.

**Next step:** Check average order value and product mix as well as volume; a feed or price change often shows here first.

**Logged changes before this (possible causes):**
- 08 Dec (names this campaign): 2026-12-08 10:00 IST · Google Ads · agent: bid-manager, approved by Akarsh
- 11 Dec (names this campaign): 2026-12-11 16:05 IST · Google Ads · agent: bid-manager, approved by Akarsh
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer

### OPPORTUNITY · Search - Competitor alts: Budget-limited while beating target (35% impression share lost to budget)

CPA INR 621 against target INR 900.

**Next step:** Move budget here from campaigns above target, in steps of about 20% so Smart Bidding can adjust.

**Logged changes before this (possible causes):**
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer

### INFO · account: Broken-tracking days left out of CPA and ROAS comparisons

Left out: 10 Dec (spend and conversions both).

**Next step:** Once tracking is fixed, check whether those conversions were recovered (offline import, CAPI backfill).

**Logged changes before this (possible causes):**
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer
- 08 Dec (Google change): 2026-12-08 10:00 IST · Google Ads · agent: bid-manager, approved by Akarsh
- 11 Dec (Google change): 2026-12-11 16:05 IST · Google Ads · agent: bid-manager, approved by Akarsh

## Meta Ads

| Campaign | Spend | Δ | Conv. | CPA | Δ | CTR | Δ | ROAS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Advantage+ shopping | INR 28,221 | +3% | 52 | INR 543 | +15% | 1.31% | +1% | 4.27x |
| Prospecting - Video | INR 37,898 | -4% | 39 | INR 972 | +57% | 0.72% | -27% | 2.34x |
| Retargeting - Cart | INR 12,097 | -30% | 33 | INR 367 | +28% | 1.57% | -3% | 6.24x |
| **All campaigns** | INR 78,216 | -7% | 124 | INR 631 | +36% | 1.01% | -14% | 3.64x |

### HIGH · account: Possible tracking break on Thu 10 Dec

568 clicks and 0 conversions, against 21.9 conversions on an average day.

**Next step:** Test the conversion tag / pixel and Conversions API on the live site now; check what was deployed that day.

**Logged changes before this (possible causes):**
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer
- 03 Dec (Meta change): 2026-12-03 18:20 IST · Meta Ads · Akarsh

### HIGH · Prospecting - Video: Average daily frequency 1.74 (+32% week on week)

The same people are seeing the ads more often, and CTR is falling: creative fatigue.

**Next step:** Rotate in new creative or widen the audience; exclude recent converters from prospecting. Confirm with a 7-day frequency column in Ads Manager (above about 3 is the usual warning line).

**Logged changes before this (possible causes):**
- 03 Dec (names this campaign): 2026-12-03 18:20 IST · Meta Ads · Akarsh
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer

### HIGH · Retargeting - Cart: Spend dropped to zero in the last 2 days

Spent INR 12,097 earlier in the week.

**Next step:** Check for disapproved ads, a hit budget cap, a billing failure or an end date.

**Logged changes before this (possible causes):**
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer

### MEDIUM · Prospecting - Video: CPA up +35% week on week

CPA INR 620 -> INR 839, +20% vs target; conversions 64 -> 39 (broken-tracking days left out). CPC +37%, conversion rate +1%.

**Next step:** Split the change: is it CPC (auction) or conversion rate (site, offer, audience)? See the metrics below.

**Logged changes before this (possible causes):**
- 03 Dec (names this campaign): 2026-12-03 18:20 IST · Meta Ads · Akarsh
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer

### MEDIUM · Prospecting - Video: ROAS down -26% week on week

ROAS 3.68x -> 2.71x, target 3.0x.

**Next step:** Check average order value and product mix as well as volume; a feed or price change often shows here first.

**Logged changes before this (possible causes):**
- 03 Dec (names this campaign): 2026-12-03 18:20 IST · Meta Ads · Akarsh
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer

### MEDIUM · Prospecting - Video: CTR down -27%

CTR 0.98% -> 0.72%.

**Next step:** Google: check search terms, ad strength and new competitors in Auction insights. Meta: creative fatigue or a broader audience.

**Logged changes before this (possible causes):**
- 03 Dec (names this campaign): 2026-12-03 18:20 IST · Meta Ads · Akarsh
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer

### MEDIUM · Prospecting - Video: CPC up +39%

CPC INR 18 -> INR 25.

**Next step:** Check Auction insights (Google) or CPM trend (Meta), and any bid strategy or target change.

**Logged changes before this (possible causes):**
- 03 Dec (names this campaign): 2026-12-03 18:20 IST · Meta Ads · Akarsh
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer

### INFO · account: Broken-tracking days left out of CPA and ROAS comparisons

Left out: 10 Dec (spend and conversions both).

**Next step:** Once tracking is fixed, check whether those conversions were recovered (offline import, CAPI backfill).

**Logged changes before this (possible causes):**
- 10 Dec (site or tracking change): 2026-12-10 11:30 IST · Website · developer
- 03 Dec (Meta change): 2026-12-03 18:20 IST · Meta Ads · Akarsh

## Change log review

Sources: examples/CHANGELOG.md.

- **INFO** · 11 Dec · 2026-12-11 16:05 IST · Google Ads · agent: bid-manager, approved by Akarsh: Too early to judge. Made 2 days ago; bidding and Meta delivery need about 7 days (and ~50 conversions on Meta) to settle.
- **MEDIUM** · 10 Dec · 2026-12-10 11:30 IST · Website · developer: Logged without why, undo, check on. Add them, or the change can't be judged or rolled back.
- **INFO** · 10 Dec · 2026-12-10 11:30 IST · Website · developer: Too early to judge. Made 3 days ago; bidding and Meta delivery need about 7 days (and ~50 conversions on Meta) to settle.
- **INFO** · 08 Dec · 2026-12-08 10:00 IST · Google Ads · agent: bid-manager, approved by Akarsh: Too early to judge. Made 5 days ago; bidding and Meta delivery need about 7 days (and ~50 conversions on Meta) to settle.
- **INFO** · 03 Dec · 2026-12-03 18:20 IST · Meta Ads · Akarsh: Check-on date 10 Dec has arrived. Compare before and after for the campaigns it touched, and write the verdict in the log.
- **MEDIUM** · 08 Dec · 2026-12-08 10:00 IST · Google Ads · agent: bid-manager, approved by Akarsh: 2 changes to 'generic - form builder' within 14 days. Stacked changes make it impossible to say which one moved the numbers; space them out.

---

Thresholds used: pacing_over=1.1, pacing_under=0.85, cpa_up=0.3, roas_down=0.25, ctr_down=0.25, cpc_up=0.3, cpm_up=0.3, min_conversions=10, min_clicks=200, zero_conv_cpa_multiple=2.0, lost_is_budget=0.2, meta_daily_frequency=1.6, meta_frequency_up=0.25, conversion_lag_days=3, learning_days=7
