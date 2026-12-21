# Skills map

Three levels, and I only use the first two when there's evidence:

- **Practiced:** I built or ran something with it. Link included.
- **Studied:** I've read the sources and can explain it, but haven't done it for real yet.
- **Next:** on the roadmap, not started.

Updated 21 Dec 2026. The skill list comes from the 18 marketing engineer job posts I read (see [LEARNING.md](../LEARNING.md)).

## AI search visibility (AEO / GEO)

| Skill | Level | Evidence |
|---|---|---|
| AI crawler access (robots.txt for search, on-request and training bots) | Practiced | `ai_readiness_check.py` checks 14 crawlers; run on 12 sites |
| llms.txt and AI facts pages | Practiced | checker reads both; templates in aeo-playbook |
| Breaking down why AI recommends a brand | Practiced | [Tally case study](https://github.com/akarsh-roy/aeo-playbook/blob/main/case-studies/tally.md) |
| Turning findings into prioritized fixes | Practiced | five-move audit, 21-fix library; tryprofound.com audit (26 fixes) |
| Share of voice and citation counting | Practiced (tool) | `share_of_voice.py`, used on [50 answers from OpenAI's model](https://github.com/akarsh-roy/openbot-marketing-team/blob/main/research/README.md#which-form-builder-does-openais-model-name) |
| Running a full prompt panel (many questions × several assistants × several runs) | Next | run on OpenAI's model (10 questions, 5 runs each); the other assistants are still to do |
| Query fan-out, citation share, off-page authority (reviews, "best of" lists, communities) | Studied | Tally case study, Profound's course outline |
| AEO experiments with a control | Studied | plan in [roadmap.md](roadmap.md) |
| Tools: Profound, Peec AI, Scrunch, AirOps | Studied | read their sites and checked them with my tool; haven't used them as a customer |

## Technical SEO

| Skill | Level | Evidence |
|---|---|---|
| Structured data (JSON-LD, schema.org) | Studied | checker detects it; haven't written it for a client |
| Readable-without-JavaScript checks | Practiced | checker measures it |
| Site performance and accessibility audits (Lighthouse, axe) | Practiced | tryprofound.com audit |
| Google Search Console, Bing Webmaster Tools, IndexNow | Next | |
| Crawling, indexing, internal linking at scale (Screaming Frog, Ahrefs/Semrush) | Next | |

## Building (the "engineer" part)

| Skill | Level | Evidence |
|---|---|---|
| Building tools with Claude Code | Practiced | both tools; I direct the build and can walk through every part |
| Python on my own | Next | reading my tools line by line is step one |
| LLM APIs for automated tracking (OpenAI, Anthropic, Perplexity, Gemini) | Next | roadmap, Feb–Mar 2027 |
| Agents and workflow tools (Claude Agent SDK, n8n, Make, Clay) | Studied | weekly ads agent spec + scheduled GitHub Action; running one end to end is next |

## Measurement and paid media

| Skill | Level | Evidence |
|---|---|---|
| Google, Microsoft, Apple Search Ads, Meta and 6 more ad platforms | Practiced (3 yrs) | Dentsu and Omnicom (IPG) |
| Budget pacing against KPI targets | Practiced | ₹8+ crore a month; Excel pacing tool, Q4 2025 Certificate of Excellence |
| GA4, Adobe Analytics, SA360, AppsFlyer reporting | Practiced | client reporting at both agencies |
| Weekly account health checks: pacing, tracking breaks, CPA/ROAS, impression share, frequency | Practiced (3 yrs by hand; now automated) | [weekly_ads_check.py](../paid-media-automation/weekly_ads_check.py), tested on synthetic data |
| Change logs that trace performance to the change behind it | Practiced | change-log review in the weekly check; this repo's own [CHANGELOG](../CHANGELOG.md) |
| Agents that report and humans that approve | Practiced (spec) | [weekly-ads-check agent](../paid-media-automation/agent/weekly-ads-check.md) |
| Competitor ad research (Meta Ad Library, Google Ads Transparency Center) | Practiced (by hand on the job; now scripted) | [ad_library_research.py](../content-agents/ad_library_research.py) |
| Creative briefs and angle testing | Practiced | [make_content.py](../content-agents/make_content.py), [example concepts](../content-agents/examples/concepts.md) |
| AI image and video generation via API (Higgsfield) | Practiced (code, tested against a stand-in server) | [higgsfield_render.py](../content-agents/higgsfield_render.py); first live render is next |
| Google Ads API and Meta Marketing API | Next | where the agent pulls data instead of exports |
| AI-assistant referrals as their own channel in GA4 | Studied | method written in the playbook |
| Attribution to pipeline in a CRM (HubSpot) | Next | |
| ChatGPT Ads | Next | small test planned for May–Jun 2027 |
