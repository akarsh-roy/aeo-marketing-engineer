# What I've learned so far

The ideas behind the work, in my own words. Sources are in [LEARNING.md](../LEARNING.md) and the [Tally case study](https://github.com/akarsh-roy/aeo-playbook/blob/main/case-studies/tally.md).

## How AI decides who to name

1. **AI can only recommend what it can read.** Each AI company runs separate crawlers: one for search, one that fetches a page when a user asks, and one for training. Blocking the training bot doesn't hide you from search, but blocking the search bot does. The first check on any site is robots.txt.
2. **Then it has to choose you.** AI leans on what other people say: reviews, "best of" lists, comparison articles, community threads. A brand that only talks about itself gets fewer mentions than one others talk about.
3. **Then it has to find the answer on your page.** Plain, visible text that answers the buyer's question directly. Text drawn in a canvas or hidden from people doesn't count.

## What Tally taught me

Five moves, none of them tricks:
- **Others say it:** make it easy for people to recommend you.
- **Write the answer down:** the pages AI should quote, such as "alternative to X" and "best form builder for Y".
- **A page of facts:** pricing, features, limits, in one place AI can read (tally.so/ai-info).
- **Live inside AI apps:** be usable from within the assistant, not only findable.
- **Ask every customer "How did you find us?":** a survey catches AI-driven sign-ups that referral data alone misses.

## Measuring it honestly

- **AI answers change from run to run.** Ask each question several times, in clean sessions, before trusting a share-of-voice number.
- **API answers aren't what people see in the apps.** Automate with the APIs, but keep some manual checks.
- **Prove business value three ways:** AI referrals in GA4, "How did you find us?" answers, and pipeline.

## Things I've learned to say plainly

- **llms.txt is cheap but unproven.** It's a proposal; there's no public evidence it changes answers, and Google says it doesn't use it. Tally has one anyway because it costs nothing.
- **For Google's AI Overviews and AI Mode,** Google says there's no special optimization beyond SEO basics. The page must be indexed and eligible for a snippet.
- **Nobody can promise a ranking in ChatGPT.** You can promise measurement and the fixes most likely to move it.
- **My tools have limits.** My checker looks for a facts page at fixed addresses, so its "no" is a lead, not a finding, until I've looked.

## What carries over from paid search

| Paid search | AI search |
|---|---|
| Query mining | Prompt research: the questions buyers ask AI |
| Match types | Question variants and query fan-out |
| Impression share | Share of voice in AI answers |
| Budget pacing on a schedule | Running a question panel on a schedule |
| Ad copy tests | Page changes with a control group |
