#!/usr/bin/env python3
"""Turn competitor ad research into ad concepts tailored to one business.

Reads research.json (from ad_library_research.py) and brand.json (the business:
offer, audience, true proof points, tone, look), picks the angles worth testing,
and writes concepts.json: for each concept, the reason it was picked, first-draft
copy built only from the brand's own facts, and the image and video prompts that
higgsfield_render.py sends to Higgsfield.

The copy is a starting draft. The agent (agent/content-agent.md) rewrites it in
the brand's voice; a human approves before anything is rendered or run.

Usage:
  python3 make_content.py --research research.json --brand brand.json --out concepts.json --md concepts.md

Python 3.9+, standard library only.
"""
import argparse
import json
import sys

# How each angle becomes a concept. {placeholders} come from brand.json.
PLAYBOOK = {
    "AI / new channel": {
        "hook": "{question}",
        "body": "{insight} {name} shows you {outcome}.",
        "scene": "a {audience_singular} looking at a phone, an AI chat answer on screen recommending a business, {setting}",
    },
    "free offer": {
        "hook": "{offer}. No call needed.",
        "body": "{offer_detail}",
        "scene": "a clean one-page report on a desk beside a coffee, {setting}",
    },
    "authority / data": {
        "hook": "{stat}",
        "body": "{stat_meaning} {name}: {offer_short}.",
        "scene": "a main street crowd where several people are looking at AI chat answers on their phones, {setting}",
    },
    "comparison": {
        "hook": "Your competitor got named. Did you?",
        "body": "{comparison_line} {offer}.",
        "scene": "two shopfronts side by side at dusk, one lit warmly, one dark, {setting}",
    },
    "pain / fear": {
        "hook": "{pain}",
        "body": "{pain_fix} {offer}.",
        "scene": "an empty waiting room with an unanswered phone, soft natural light, {setting}",
    },
    "outcome / results": {
        "hook": "{outcome_hook}",
        "body": "{offer_detail}",
        "scene": "a busy, cheerful {place} with customers arriving, {setting}",
    },
    "speed / ease": {
        "hook": "{time_to_value}. That's it.",
        "body": "{offer_detail}",
        "scene": "a hand tapping a single button on a phone, {setting}",
    },
    "social proof": {
        "hook": "{proof_hook}",
        "body": "{offer_detail}",
        "scene": "a {audience_singular} smiling at a laptop in their shop, {setting}",
    },
    "price / discount": {
        "hook": "{price_hook}",
        "body": "{offer_detail}",
        "scene": "a simple price tag reading FREE on a plain background, {setting}",
    },
    "urgency": {
        "hook": "{urgency_hook}",
        "body": "{offer_detail}",
        "scene": "a clock and a phone on a counter, morning light, {setting}",
    },
}


def fill(template, brand, angle):
    vals = dict(brand.get("copy_blocks", {}))
    vals.update({k: v for k, v in brand.items() if isinstance(v, str)})
    try:
        return template.format(**vals)
    except KeyError as missing:
        return f"[{angle}: add '{missing.args[0]}' to brand.json copy_blocks]"


def pick(research, brand, n):
    """Openings first (angles rivals don't use), then proven angles, skipping what the brand rules out."""
    banned = set(brand.get("never_use_angles", []))
    usable = [a for a in PLAYBOOK if a not in banned]
    chosen = []
    for a in research["unused_angles"] + research["rare_angles"]:
        if a in usable and a not in chosen:
            chosen.append((a, "opening: few or no competitors use it"))
    for a, cnt in sorted(research["proven_angles"].items(), key=lambda x: -x[1]):
        if cnt and a in usable and a not in [c[0] for c in chosen]:
            chosen.append((a, f"proven: in {cnt} long-running competitor ads"))
    for a in reversed(brand.get("always_test_angles", [])):
        if a in usable:
            chosen = [c for c in chosen if c[0] != a]
            chosen.insert(0, (a, "always tested for this brand"))
    return chosen[:n]


def concepts_for(research, brand, n):
    style = brand["visual_style"]
    out = []
    for i, (angle, why) in enumerate(pick(research, brand, n), 1):
        pb = PLAYBOOK[angle]
        scene = fill(pb["scene"], brand, angle)
        image_prompt = (f"{scene}. {style['look']}. Colour palette: {', '.join(style['colours'])}. "
                        f"Leave clear empty space {style['text_space']} for a headline. "
                        "No text, no logos, no brand names, no real people's likenesses.")
        out.append({
            "id": f"c{i:02d}",
            "angle": angle,
            "why": why,
            "hook": fill(pb["hook"], brand, angle),
            "primary_text": fill(pb["body"], brand, angle),
            "cta": brand.get("cta", "Learn more"),
            "landing_page": brand.get("landing_page", ""),
            "image": {"model": brand.get("higgsfield", {}).get("image_model", "higgsfield-ai/soul/v2/standard"),
                      "prompt": image_prompt},
            "video": {"model": brand.get("higgsfield", {}).get("video_model", "minimax/hailuo-2.3/standard/image-to-video"),
                      "prompt": f"{style['motion']}. {scene}.", "duration": 6},
            "formats": brand.get("formats", ["1:1 feed", "9:16 story/reel"]),
            "status": "draft: needs human approval",
        })
    return out


def check_claims(concepts, brand):
    """Every number in the copy must appear in the brand's sourced proof points."""
    allowed = " ".join(p["claim"] for p in brand.get("proof_points", []))
    problems = []
    for c in concepts:
        for field in ("hook", "primary_text"):
            for numtok in __import__("re").findall(r"\d[\d,.%]*", c[field]):
                if numtok not in allowed:
                    problems.append(f"{c['id']} {field}: '{numtok}' isn't in brand.json proof_points")
            if c[field].startswith("["):
                problems.append(f"{c['id']} {field}: {c[field]}")
    return problems


def concepts_md(concepts, brand, problems):
    lines = [f"# Ad concepts for {brand['name']}", "",
             "First drafts from the competitor research. Copy uses only the brand's own facts; "
             "a human approves each concept before it's rendered or run.", ""]
    if problems:
        lines += ["**Fix before approving:**", ""] + [f"- {p}" for p in problems] + [""]
    for c in concepts:
        lines += [f"## {c['id']} · {c['angle']}", "", f"*Why:* {c['why']}", "",
                  f"**Hook:** {c['hook']}  ", f"**Text:** {c['primary_text']}  ", f"**CTA:** {c['cta']}", "",
                  f"**Image prompt** (`{c['image']['model']}`): {c['image']['prompt']}", "",
                  f"**Video prompt** (`{c['video']['model']}`, {c['video']['duration']} s, from the image): {c['video']['prompt']}", ""]
    if brand.get("proof_points"):
        lines += ["## Sources for every claim", ""] + [f"- {p['claim']}: {p['source']}" for p in brand["proof_points"]] + [""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--research", required=True)
    ap.add_argument("--brand", required=True)
    ap.add_argument("--n", type=int, default=4, help="how many concepts")
    ap.add_argument("--out", required=True, help="concepts JSON (input to higgsfield_render.py)")
    ap.add_argument("--md", help="concepts Markdown for review")
    args = ap.parse_args()
    research = json.load(open(args.research, encoding="utf-8"))
    brand = json.load(open(args.brand, encoding="utf-8"))
    concepts = concepts_for(research, brand, args.n)
    problems = check_claims(concepts, brand)
    json.dump({"brand": brand["name"], "concepts": concepts, "problems": problems},
              open(args.out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    if args.md:
        open(args.md, "w", encoding="utf-8").write(concepts_md(concepts, brand, problems))
    print(f"wrote {args.out}: {len(concepts)} concepts, {len(problems)} problems to fix")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
