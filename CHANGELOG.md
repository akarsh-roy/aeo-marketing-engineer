# Changelog

## 2026-12-13 21:40 IST · Claude Code (Opus 5.5) for Akarsh

- **What:** first version of the repo (profile, offers). Working notes are kept separately.

## 2026-12-13 22:20 IST · Claude Code (Opus 5.5) for Akarsh

- **What:** turned this repo into a public-facing learning portfolio: new `LEARNING.md` (dated log, 6 Dec to 13 Dec 2026), `learning/skills-map.md` (practiced / studied / next, with evidence), `learning/takeaways.md`, `learning/roadmap.md`; README and profile rewritten in first person for founders. Working notes were moved out before the first publish.
- **Why:** Akarsh: "I want my repo so that founders/companies can see what all learning I have done."
- **Evidence:** every log entry was checked against a saved file.
- **Open:** Profound University is listed as "next", not "in progress", until Akarsh confirms the course is started.
- **Status:** published 2026-12-13 ~22:45 IST with Akarsh's yes ("Yes, publish both") as public repos akarsh-roy/aeo-marketing-engineer and akarsh-roy/aeo-playbook. Commits use GitHub's no-reply email, not a personal one. All aeo-playbook links checked: HTTP 200.
- **Undo:** `git revert` this commit.
- **Check on:** 2026-12-20: add any new learning entries; confirm the Profound course status.

## 2026-12-13 22:50 IST · Claude Code (Opus 5.5) for Akarsh

- **What:** marked the proof links public and the GitHub username confirmed (`gh auth` shows akarsh-roy).
- **Why:** both repos went public today.
- **Undo:** revert this pull request.

## 2026-12-13 23:30 IST · Claude Code (Opus 5.5) for Akarsh

- **What:** added `paid-media-automation/`: `weekly_ads_check.py` (Google Ads + Meta Ads weekly check that flags problems and matches each to changes logged in a CHANGELOG.md, locally or on GitHub), an agent spec, an example GitHub Action, synthetic example data and a sample report. Added it to the README, learning log, skills map and profile.
- **Why:** Akarsh asked for "a facebook ads and google ads automation weekly report check by agents and flags problems and review change logs from github", written with his full platform knowledge.
- **Evidence:** the sample run on synthetic data catches all six planted problems and leaves the two control campaigns unflagged; `--github` was tested against this repo's own CHANGELOG.
- **Not done:** no real account data; the Google Ads API and Meta Marketing API pull is described, not built.
- **Undo:** revert this pull request.
- **Check on:** 2026-12-27: run it on one real (private) export and note anything it missed.

## 2026-12-14 00:30 IST · Claude Code (Opus 5.5) for Akarsh

- **What:** added `content-agents/`: competitor ad research (Meta Ad Library API + hand-noted Google Ads Transparency Center ads), concept generation from a brand file with a claim check, Higgsfield API rendering (image, then image-to-video; dry run by default, job cap), an agent spec, and an example run for OnceWhile. Added it to the README, learning log, skills map and profile.
- **Why:** Akarsh asked for "content generation agents that take list of competitors, check the ads library, and generate content tailored to my business using Higgsfield API".
- **Evidence:** API details from docs.higgsfield.ai and Meta's ads_archive reference (read 2026-12-13). The research and concept steps ran on synthetic competitors. The render step ran end to end against a local stand-in server. One test call reached the real Higgsfield API with fake credentials by mistake and was refused (HTTP 401), so nothing was generated or charged.
- **Not done:** no live Ad Library token or Higgsfield key used; no real creative rendered.
- **Undo:** revert this pull request.
- **Check on:** 2026-12-27: run it live once for OnceWhile with a small job cap and add the renders to the learning log.

## 2026-12-21 20:42 IST · Claude Code (Opus 5.5) for Akarsh

- **What:** added the AI Visibility Tracker to the README and profile; removed the US local business report and the empty LinkedIn note.
- **Why:** the tracker wasn't mentioned anywhere, and the US report is no longer offered.
- **Status:** waiting for Akarsh's review in the pull request.
- **Undo:** revert this pull request.
- **Check on:** when Akarsh shares a LinkedIn link, add it to the profile.

## 2026-12-21 21:14 IST · Claude Code (Opus 5.5) for Akarsh

- **What:** removed file paths and notes about private working files from this log.
- **Why:** they pointed to files readers can't open.
- **Status:** published with Akarsh's yes.
- **Undo:** revert this pull request.

## 2026-12-21 21:15 IST · Claude Code (Opus 5.5) for Akarsh

- **What:** removed the offers page and its link in the README.
- **Why:** Akarsh asked for it.
- **Status:** published with Akarsh's yes.
- **Undo:** revert this pull request.

## 2026-12-21 21:16 IST · Claude Code (Opus 5.5) for Akarsh

- **What:** simplified the profile, README intro and one learning-log heading.
- **Why:** Akarsh asked for it. The repo is a record of learning and work.
- **Status:** published with Akarsh's yes.
- **Undo:** revert this pull request.

## 2026-12-21 21:17 IST · Claude Code (Opus 5.5) for Akarsh

- **What:** described client work in general terms, and updated the Tally panel status.
- **Why:** Akarsh asked for it, and the results of 14 December were missing here.
- **Status:** published with Akarsh's yes.
- **Undo:** revert this pull request.

## 2026-12-22 21:46 IST · Claude Code (Opus 5.6) for Akarsh

- **What:** the content-agents example (README row and `brand.json` note) says its OnceWhile offer has ended and what OnceWhile does now.
- **Why:** Akarsh: OnceWhile isn't an education platform, and "do github changes to all". It builds AI employees for founders.
- **Status:** published at Akarsh's request.
- **Undo:** revert this pull request.
