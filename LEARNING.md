# Learning log

Newest first. Each entry: what I set out to learn, how, what I made from it, and the proof. I add an entry only when something came out of it.

---

## 13 Dec 2026 · Content agents: competitor ads in, on-brand creative out

- **How:** read Meta's Ad Library API documentation and Higgsfield's API docs. Then turned my usual pre-sprint routine into a three-step agent: read what rivals run, find the angles, brief the creative. Built with Claude Code.
- **Learned:**
  - The Ad Library API only returns commercial ads that were delivered in the EU, so US-only rivals still need a manual look. Google's Ads Transparency Center has no public API at all.
  - With spend hidden, how long an ad keeps running is the best public signal that it works.
  - Generated creative needs guardrails in code: copy built only from sourced facts, a number check that blocks rendering, no competitor or real-person likeness, and a hard cap on paid render jobs.
- **Made:** [content-agents](content-agents/): research, concept and Higgsfield render scripts, the [agent](content-agents/agent/content-agent.md), and an example run for OnceWhile: a [competitor brief](content-agents/examples/brief.md) and [four concepts](content-agents/examples/concepts.md).

## 13 Dec 2026 · Automating the weekly Google Ads and Meta Ads check

- **How:** took the checks I run on Google Ads and Meta accounts every week and wrote them down as rules, then built them with Claude Code into a script and an agent spec. Tested on synthetic exports with six problems planted.
- **Learned:** what makes an automated check trustworthy rather than noisy. Ignore small numbers. Leave broken-tracking days out of CPA comparisons, or one bad day sets off alarms everywhere. Respect conversion lag and learning periods. And keep a change log with *why*, *undo* and *check on* for every change, so a drop can be traced to what caused it.
- **Made:** [paid-media-automation](paid-media-automation/): `weekly_ads_check.py`, the [agent](paid-media-automation/agent/weekly-ads-check.md), a scheduled GitHub Action, and a [sample report](paid-media-automation/examples/sample-report.md) that catches all six planted problems.

## 13 Dec 2026 · What a "marketing engineer" job actually asks for

- **How:** read all 18 roles listed on marketingengineer.jobs (Profound, Lovable, Gong, Toast, Avenue Z, PingAura and others) and sorted what they ask for.
- **Learned:** the role comes in three flavours: owning AI search visibility, building agents and automations that replace manual marketing work, and sitting with clients to build workflows. Nearly every post asks for prompt sets and citation tracking, structured data (JSON-LD), building with tools like Claude Code, and attribution through to pipeline.
- **Made:** a skills map with my honest gaps ([learning/skills-map.md](learning/skills-map.md)).

## 13 Dec 2026 · Testing my checker on the AI-search industry itself

- **How:** ran `ai_readiness_check.py` on 12 sites, mostly AI search companies (Peec AI, AthenaHQ, Evertune, Otterly.AI, Goodie, Relixir, Gauge, AirOps, Writesonic and others), plus tally.so.
- **Learned:** all 11 sites the checker could read (one returned nothing) allow AI search crawlers, and all but one publish llms.txt. Only two showed an AI facts page where I looked for one. It also taught me a limit of my tool: it looks for that page at a few fixed addresses, so a "no" has to be checked by eye before I quote it.
- **Next:** make the checker find facts pages from the homepage's links instead of guessing addresses.

## 11 Dec 2026 · How Tally made AI its biggest source of customers

- **How:** started from Chris Koerner's video on Tally (10 Dec 2026), then checked every number against Tally's own blog, its AI info page and llms.txt, Foundation's write-up with SimilarWeb data, the GEO research paper (Princeton and others, KDD 2024), and Google's guidance on AI features.
- **Learned:** Tally's growth breaks into five repeatable moves: get other people to recommend you, write down the answers you want AI to give, give AI a page of facts, put the product inside the AI apps, and ask every new customer how they found you.
- **Made:** the [Tally case study](https://github.com/akarsh-roy/aeo-playbook/blob/main/case-studies/tally.md), the five-move audit, a library of 21 fixes and page templates, all in [aeo-playbook](https://github.com/akarsh-roy/aeo-playbook).

## 11 Dec 2026 · Measuring AI visibility with code

- **How:** read the crawler documentation from OpenAI, Anthropic, Perplexity and Google, then built two tools with Claude Code (Python, standard library only).
- **Learned:** AI companies run separate crawlers for search, for fetching a page a user asked about, and for training. Blocking training doesn't block search, and many sites block the wrong one. AI answers also vary from run to run, so every question needs several runs before a share-of-voice number means anything.
- **Made:** [`ai_readiness_check.py`](https://github.com/akarsh-roy/aeo-playbook/blob/main/tools/ai_readiness_check.py) (14 AI crawlers, llms.txt, facts page, structured data, how much of the page is readable without JavaScript) and [`share_of_voice.py`](https://github.com/akarsh-roy/aeo-playbook/blob/main/tools/share_of_voice.py).

## 11 Dec 2026 · What the AI-search company I'd most like to join hires for

- **How:** read Profound's open roles and the outline of Profound University's AEO course and certifications.
- **Learned:** the vocabulary the industry uses: query fan-out, citation share, prompt libraries, the "fetchable, chosen, extractable" checks. And that my paid-search background is rare in AEO now that AI assistants sell ads.
- **Made:** a 12-month study plan ([learning/roadmap.md](learning/roadmap.md)).

## 10–11 Dec 2026 · Turning a playbook into advice for real businesses

- **How:** worked through the Tally video twice (watched, then transcribed and listened again) and adapted it for local businesses and then for any business type: software, online stores, services, creators.
- **Learned:** the same moves apply everywhere, but the questions buyers ask and the sites AI trusts change by business type (review sites for local trades, G2 and comparison pages for software, marketplaces for stores).
- **Made:** two working playbooks with 16 and 21 fixes, plus a free AI visibility report format, used by my own business, [OnceWhile](https://oncewhile.com).

## 10 Dec 2026 · Explaining AEO in plain English

- **How:** wrote six explainers: getting recommended by AI, AEO vs GEO vs SEO, what a marketing engineer is, measuring AI visibility, AEO for every business, and choosing an AEO agency. Also built the pages AI reads: llms.txt, a facts page, structured data, a sitemap.
- **Learned:** text drawn in a canvas or hidden from people is invisible to crawlers or breaks Google's spam rules, so content for AI has to be real, visible pages.
- **Status:** drafts, not published.

## 6 Dec 2026 · Auditing an AEO leader's own website

- **How:** audited tryprofound.com with Lighthouse, axe (accessibility) and screen recordings of every hover and animation.
- **Learned:** how to grade a site on performance, accessibility and usability, and how to rank fixes by impact.
- **Made:** a 26-fix audit, from a broken llms.txt link to a 20.7-second mobile load.

---

## Before December 2026: paid media (on the job)

Three years at Dentsu and Omnicom (IPG): Google Ads, Microsoft Ads, SA360, Apple Search Ads, Meta, TikTok, LinkedIn and more; GA4, Adobe Analytics and AppsFlyer reporting; budgets up to ₹8+ crore (about $0.9M) a month. B.E. Computer Science, Chandigarh University, 2024.
