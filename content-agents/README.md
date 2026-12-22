# Content agents: from competitors' ads to your own creative, rendered with Higgsfield

**Give it a list of competitors. It reads what they're running in the ad libraries, works out which angles keep running (and which nobody uses), writes ad concepts that fit your business, and renders images and short videos for the approved ones with the Higgsfield API.**

The same work a performance team does before every creative sprint: look at the ad libraries, spot the pattern, brief the designer. Here an agent does the legwork, and a person still signs off.

| Step | File | Does |
|---|---|---|
| 1. Research | [`ad_library_research.py`](ad_library_research.py) | Pulls competitors' ads from Meta's Ad Library API (plus ads you noted from Google's Ads Transparency Center), scores angles, finds the openings |
| 2. Concepts | [`make_content.py`](make_content.py) | Picks angles to test, drafts copy **only from your business's own sourced facts**, writes image and video prompts |
| 3. Render | [`higgsfield_render.py`](higgsfield_render.py) | Sends approved concepts to Higgsfield: text-to-image, then image-to-video. Dry run by default |
| The agent | [`agent/content-agent.md`](agent/content-agent.md) | Runs all three, rewrites the copy in the brand's voice, and stops for approval twice |
| Example | [`examples/`](examples/) | A run for **OnceWhile**, my own business, against three synthetic competitors. It uses the offer from early December 2026, a free AI report, which has ended; [OnceWhile](https://oncewhile.com) now builds AI employees for founders in India |

```text
competitors.csv ─► ad_library_research.py ─► brief.md ─┐
(Meta Ad Library API,                                  ├─► make_content.py ─► concepts.md ─► human approves ─► higgsfield_render.py ─► images + videos
 Google Transparency notes)          brand.json ───────┘   (claims checked                     (status: approved)   (dry run, then --render
                                     (facts, look, tone)    against brand.json)                                       with a job cap)
```

## Run it

```bash
# 1. What are competitors running?
python3 ad_library_research.py --competitors competitors.csv --countries DE,FR,IE \
  --manual google_notes.csv --brand brand.json --out research.json --brief brief.md

# 2. Concepts for my business
python3 make_content.py --research research.json --brand brand.json --out concepts.json --md concepts.md

# 3. Mark the ones you like "approved" in concepts.json, then:
python3 higgsfield_render.py --concepts concepts.json --out renders/                          # dry run: shows jobs, spends nothing
python3 higgsfield_render.py --concepts concepts.json --out renders/ --render --max-jobs 4    # needs HF_API_KEY_ID / HF_API_KEY_SECRET
```

Python 3.9+, standard library only.

## How each step thinks

### 1. Reading the ad libraries

- **Meta Ad Library API** (`ads_archive`): searched by each competitor's Facebook page ID. Meta's rule matters here: **commercial ads come back only if they were delivered in the EU**; elsewhere the API returns only social-issue, election and political ads, and it never gives spend or impressions for commercial ads. So for a US-only rival, open the [Ad Library](https://www.facebook.com/ads/library/) website and note the ads by hand (`--manual`).
- **Google Ads Transparency Center** has no public API, so its ads come in through the same hand-noted CSV (`competitor, platform, text, headline, first_seen, last_seen, url`).
- **Longevity is the signal.** An ad that has run 30+ days is counted as *proven*: advertisers rarely keep paying for an ad that doesn't convert. Spend isn't public, so how long an ad runs is the best stand-in for "it works".
- **Angles, not ads.** Each ad is tagged with the angles it uses: price, free offer, social proof, speed, pain, comparison, data, outcome, urgency, AI. The brief shows what share of the market uses each, which ones show up in proven ads, and which **nobody uses**: the openings.

### 2. Concepts tailored to the business

`brand.json` is the business on one page:
- the offer and the CTA;
- the audience;
- **proof points, each with its source**;
- the copy blocks in its own words;
- the look (style, colours, where the headline sits, how the camera moves);
- angles it must never use, and the reason for each.

The concept step:
- **picks angles:** openings first, then proven ones, always skipping the brand's banned list. The OnceWhile example bans social proof, results and urgency until there are customers to show, and bans speed until a turnaround time is promised;
- **drafts copy only from brand.json,** so nothing about the business is made up. Then it **checks every number** in the copy against the sourced proof points, and blocks rendering if one isn't there;
- **writes image prompts** with space left for the headline, in the brand's palette, and with no text, logos, brand names or real people's likenesses. Headlines go on in the ad tool, where they can be edited and A/B tested;
- **writes video prompts** in the brand's motion style, built from the approved image.

### 3. Rendering with Higgsfield

Per [Higgsfield's API docs](https://docs.higgsfield.ai):
- **The call:** `POST https://api.higgsfield.ai/{model_id}` with the header `Authorization: Key {id}:{secret}`. The response has a `status_url` to poll until `completed` (also `failed`, `nsfw` or `canceled`). An image comes back at `images[0].url`, a video at `video.url`.
- **Default models:** SOUL V2 (`higgsfield-ai/soul/v2/standard`) for images and Hailuo 2.3 Standard image-to-video (`minimax/hailuo-2.3/standard/image-to-video`, 6 or 10 seconds). Both can be changed in `brand.json`.
- **Downloads straight away,** because output URLs expire after about 7 days.
- **Spend guard:** dry run unless `--render` is given; only concepts marked `approved` are rendered; a `--max-jobs` cap applies (one image plus one video is 2 jobs); and an idempotency key on every submit, so a retry can't double-charge. Failed and moderated jobs aren't charged.

## What the example run shows

Against three synthetic competitors (a local SEO agency, review software, an AI visibility tool), the [brief](examples/brief.md) finds:
- **Free offers and outcome promises are everywhere.**
- **AI is used by the one AI tool,** whose ads talk to marketing teams, not local owners.
- **Nobody uses pain, comparison or data.**

The [concepts](examples/concepts.md) for OnceWhile lead with those openings:
- "Does ChatGPT know your business?"
- "A customer asks ChatGPT for a dentist near them. Whose name comes up?"
- "Your competitor got named. Did you?"
- a BrightLocal stat, with its source.

The render step's dry run plans 8 Higgsfield jobs (4 images, 4 videos) and sends nothing.

## Limits

- **Not run against live services yet.** No real Ad Library token or Higgsfield key has been used. The Higgsfield calls follow the official docs and were tested end to end (auth header, polling, image-to-video handoff, downloads) against a local stand-in server. The competitors in the example are synthetic; OnceWhile and its one statistic are real.
- **The angle tags come from keyword rules,** so read the brief, not just the table. An LLM pass would tag more precisely.
- **The Ad Library shows what runs, not what wins.** Longevity is a proxy; your own test is the proof.
- **Ad policies still apply:** comparison ads, AI-generated people and health or finance claims have platform rules. The agent checks them before anything is published.
