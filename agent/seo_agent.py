#!/usr/bin/env python3
"""
HookAndFlow Autonomous SEO Blog Agent v2.0 (GitHub Actions — $0 Forever, 7 GB RAM)
Upgrades in v2.0:
  - Auto-generates bespoke 1200x630 SVG Featured Cover Image per post (public/images/<slug>-cover.svg)
  - Auto-generates inline 4-step Workflow Architecture Diagram SVG per post (public/images/<slug>-diagram.svg)
  - Verified Dec 2026 models: gemini-3.5-flash-lite + Groq openai/gpt-oss-120b
  - Automatic 3x retry on temporary 503/429 spikes + strict=False JSON parsing
  - Clean plain-text Telegram alerts (never blocked by Markdown underscores)
"""

import json
import os
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEYWORDS_FILE = ROOT / "agent" / "keywords.json"
PUBLISHED_FILE = ROOT / "agent" / "published_posts.json"
DRAFTS_DIR = ROOT / "agent" / "drafts"
BLOG_DIR = ROOT / "src" / "content" / "blog"
IMAGES_DIR = ROOT / "public" / "images"

SITE_URL = os.environ.get("SITE_URL", "https://hookandflow.com").rstrip("/")
GUMROAD_CTA_URL = os.environ.get("GUMROAD_CTA_URL", f"{SITE_URL}/blog")
AUTO_PUBLISH = os.environ.get("AUTO_PUBLISH", "false").lower() == "true"
REPO_SLUG = os.environ.get("GITHUB_REPOSITORY", "")


def esc_xml(s: str) -> str:
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def generate_cover_svg(title: str, pillar: str) -> str:
    palettes = {
        "Pillar 1": ("#1e3a8a", "#0e7490", "#38bdf8"),
        "Pillar 2": ("#064e3b", "#0f766e", "#34d399"),
        "Pillar 3": ("#312e81", "#6d28d9", "#c084fc"),
    }
    a1, a2, dot = ("#1e3a8a", "#0e7490", "#38bdf8")
    for key, pal in palettes.items():
        if key in pillar:
            a1, a2, dot = pal
            break

    words = esc_xml(title).split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= 33:
            cur = (cur + " " + w).strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    l1 = lines[0] if len(lines) > 0 else "Automation Guide"
    l2 = lines[1] if len(lines) > 1 else ""
    l3 = lines[2] if len(lines) > 2 else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="55%" stop-color="{a1}"/>
      <stop offset="100%" stop-color="{a2}"/>
    </linearGradient>
    <pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse">
      <path d="M 48 0 L 0 0 0 48" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="1"/>
    </pattern>
  </defs>
  <rect width="1200" height="630" fill="url(#bg)"/>
  <rect width="1200" height="630" fill="url(#grid)"/>
  <g opacity="0.22" stroke="#ffffff" stroke-width="2.5" fill="none">
    <path d="M 800 175 C 880 175, 880 280, 960 280" stroke-dasharray="6 6"/>
    <path d="M 960 280 C 1030 280, 1030 390, 1090 390"/>
    <rect x="720" y="140" width="80" height="70" rx="16" fill="rgba(255,255,255,0.12)"/>
    <rect x="960" y="245" width="80" height="70" rx="16" fill="rgba(255,255,255,0.18)"/>
    <rect x="1080" y="355" width="80" height="70" rx="16" fill="rgba(255,255,255,0.12)"/>
    <circle cx="760" cy="175" r="13" fill="{dot}"/>
    <circle cx="1000" cy="280" r="13" fill="#ffffff"/>
    <circle cx="1120" cy="390" r="13" fill="{dot}"/>
  </g>
  <rect x="72" y="64" width="228" height="42" rx="21" fill="rgba(255,255,255,0.12)" stroke="rgba(255,255,255,0.25)"/>
  <circle cx="96" cy="85" r="7" fill="{dot}"/>
  <text x="114" y="91" font-family="Inter, system-ui, sans-serif" font-size="18" font-weight="700" fill="#ffffff">HookAndFlow</text>
  <rect x="72" y="142" width="400" height="36" rx="8" fill="rgba(255,255,255,0.12)"/>
  <text x="88" y="166" font-family="Inter, system-ui, sans-serif" font-size="15" font-weight="600" fill="{dot}">{esc_xml(pillar)}</text>
  <text x="72" y="262" font-family="Plus Jakarta Sans, Inter, system-ui, sans-serif" font-size="50" font-weight="800" fill="#ffffff">{l1}</text>
  <text x="72" y="328" font-family="Plus Jakarta Sans, Inter, system-ui, sans-serif" font-size="50" font-weight="800" fill="#e2e8f0">{l2}</text>
  <text x="72" y="394" font-family="Plus Jakarta Sans, Inter, system-ui, sans-serif" font-size="50" font-weight="800" fill="#cbd5e1">{l3}</text>
  <text x="72" y="552" font-family="Inter, system-ui, sans-serif" font-size="19" font-weight="500" fill="#cbd5e1">2026 Verified Blueprint  •  Comparison Tables &amp; Production Setup</text>
</svg>"""


def generate_diagram_svg(steps: list, title: str) -> str:
    clean_steps = [esc_xml(str(s))[:24] for s in (steps or [])[:4]]
    while len(clean_steps) < 4:
        clean_steps.append(["Trigger Event", "Data Processing", "AI / API Logic", "Automated Output"][len(clean_steps)])
    icons = ["⚡", "⚙️", "🤖", "🚀"]
    colors = ["#2563eb", "#0891b2", "#7c3aed", "#059669"]
    xs = [55, 290, 525, 760]
    nodes_svg = []
    for i in range(4):
        x = xs[i]
        nodes_svg.append(f"""
        <rect x="{x}" y="115" width="195" height="120" rx="16" fill="#ffffff" stroke="{colors[i]}" stroke-width="2.5"/>
        <rect x="{x}" y="115" width="195" height="34" rx="14" fill="{colors[i]}"/>
        <text x="{x + 97}" y="138" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" font-weight="700" fill="#ffffff">STEP {i+1}</text>
        <text x="{x + 97}" y="182" text-anchor="middle" font-family="Inter, sans-serif" font-size="22">{icons[i]}</text>
        <text x="{x + 97}" y="216" text-anchor="middle" font-family="Inter, sans-serif" font-size="14" font-weight="700" fill="#0f172a">{clean_steps[i]}</text>""")
        if i < 3:
            ax = x + 195
            nodes_svg.append(f'<line x1="{ax}" y1="175" x2="{ax + 40}" y2="175" stroke="#64748b" stroke-width="2.5" stroke-dasharray="5 4"/>')
            nodes_svg.append(f'<polygon points="{ax+40},175 {ax+31},169 {ax+31},181" fill="#64748b"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1010 290" width="1010" height="290">
  <rect width="1010" height="290" rx="18" fill="#f8fafc" stroke="#e2e8f0" stroke-width="2"/>
  <text x="505" y="48" text-anchor="middle" font-family="Plus Jakarta Sans, Inter, sans-serif" font-size="20" font-weight="800" fill="#0f172a">Workflow Architecture: {esc_xml(title)[:56]}</text>
  <text x="505" y="74" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" fill="#64748b">HookAndFlow Verified Automation Flow</text>
  {''.join(nodes_svg)}
</svg>"""


def http_json(url: str, payload: dict, headers: dict | None = None, timeout: int = 60, retries: int = 3) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req_headers = {"Content-Type": "application/json", "User-Agent": "HookAndFlow-Agent/2.0"}
    if headers:
        req_headers.update(headers)
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(url, data=data, headers=req_headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                wait_s = 15 * attempt
                print(f"Temporary HTTP {e.code} on attempt {attempt}/{retries}; retrying in {wait_s}s...")
                time.sleep(wait_s)
                continue
            raise RuntimeError(f"HTTP {e.code} from {url}: {body[:500]}") from e


def send_telegram(text: str) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        print("Telegram credentials not set; skipping notification.")
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        http_json(url, {
            "chat_id": chat_id,
            "text": text[:4000],
            "disable_web_page_preview": False,
        }, timeout=20, retries=2)
        print("Telegram notification sent.")
    except Exception as e:
        print(f"Telegram send warning: {e}")


def tavily_search(query: str) -> str:
    api_key = os.environ["TAVILY_API_KEY"].strip()
    res = http_json("https://api.tavily.com/search", {
        "api_key": api_key,
        "query": query,
        "search_depth": "advanced",
        "max_results": 5,
        "include_answer": True,
    })
    chunks = []
    for item in res.get("results", []):
        chunks.append(f"Source: {item.get('title', '')} ({item.get('url', '')})\n{item.get('content', '')}")
    return "\n\n".join(chunks)


def call_gemini(prompt: str, json_mode: bool = True) -> str:
    api_key = os.environ["GEMINI_API_KEY"].strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    gen_cfg = {"temperature": 0.4}
    if json_mode:
        gen_cfg["responseMimeType"] = "application/json"
    res = http_json(url, {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": gen_cfg,
    }, timeout=90, retries=3)
    return res["candidates"][0]["content"]["parts"][0]["text"]


def call_groq_critic(draft_text: str) -> str:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        return "PASS (Groq critic skipped — GROQ_API_KEY not configured)."
    res = http_json(
        "https://api.groq.com/openai/v1/chat/completions",
        {
            "model": "openai/gpt-oss-120b",
            "temperature": 0.2,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a strict US tech blog editor. Review this SEO draft for fluff, unverified pricing, or AI cliches. Reply in 2 concise plain-text sentences starting with PASS or NEEDS_EDIT.",
                },
                {"role": "user", "content": draft_text[:6000]},
            ],
        },
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=45,
        retries=2,
    )
    return res["choices"][0]["message"]["content"].strip()


def mode_write() -> None:
    keywords = json.loads(KEYWORDS_FILE.read_text(encoding="utf-8"))
    target = next((k for k in keywords if k.get("status") == "Queued"), None)
    if not target:
        send_telegram("⚠️ HookAndFlow: Koi Queued keyword nahi bacha! Weekly Keyword Researcher run karein.")
        print("No queued keywords remaining.")
        return

    published = json.loads(PUBLISHED_FILE.read_text(encoding="utf-8"))
    internal_links = "\n".join(
        f"- [{p['title']}]({p['url']})" for p in published[:15]
    ) or "None yet."

    print(f"Researching keyword: {target['keyword']}")
    research = tavily_search(f"{target['keyword']} 2026 pricing limits guide")

    slug = target["slug"]
    diagram_md_tag = f"![Workflow Architecture for {target['keyword']}](/images/{slug}-diagram.svg)"

    prompt = f"""You are a senior automation editor writing for HookAndFlow.com (US/UK/Canada solopreneurs & small teams).
Write a publication-grade, practical, 1,400-1,800 word SEO guide in crisp US English.

TARGET KEYWORD: {target['keyword']}
PILLAR: {target['pillar']}
MONETIZATION HOOK: {target['monetization_hook']}
GUMROAD / CTA LINK: {GUMROAD_CTA_URL}

LIVE WEB RESEARCH (use ONLY verified facts/numbers from here — never invent pricing):
{research}

EXISTING POSTS FOR CONTEXTUAL INTERNAL LINKS (naturally weave in 2-3 if relevant):
{internal_links}

STRICT OUTPUT FORMAT (return ONLY valid JSON, no markdown code fences):
{{
  "seo_title": "Compelling 55-62 char title with target keyword",
  "meta_description": "145-155 char meta description",
  "slug": "{slug}",
  "diagram_steps": ["Short Step 1 (<=22 chars)", "Short Step 2", "Short Step 3", "Short Step 4"],
  "faq_json_ld": "Valid minified JSON-LD string for FAQPage with 3-4 Q&As",
  "markdown_body": "Full editorial article in Markdown: 1) Start with a '> **Key Takeaways:** ...' callout blockquote (no H1), 2) Use clean H2 sections with subtle relevant icons/emojis only in key callouts, 3) Include at least one crisp Markdown comparison table, 4) Embed this exact image line right after the architecture/overview H2: {diagram_md_tag}, 5) Include a practical code/JSON config block, 6) Include a Pro Tip blockquote and a subtle Monetization CTA, 7) End with a 3-4 question FAQ section."
}}"""

    raw = call_gemini(prompt, json_mode=True)
    draft = json.loads(raw, strict=False)

    print("Waiting 15 seconds (free-tier rate-limit guard)...")
    time.sleep(15)
    critic = call_groq_critic(draft.get("markdown_body", ""))

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    final_slug = draft.get("slug") or slug
    seo_title = draft.get("seo_title", target["keyword"])
    safe_title = seo_title.replace('"', '\"')
    safe_desc = draft.get("meta_description", "").replace('"', '\"')
    safe_faq = (draft.get("faq_json_ld") or "").replace("'", "''")
    body_md = draft.get("markdown_body", "")
    word_count = len(body_md.split())

    # Generate bespoke Cover SVG + Inline Workflow Diagram SVG
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    (IMAGES_DIR / f"{final_slug}-cover.svg").write_text(
        generate_cover_svg(seo_title, target["pillar"]), encoding="utf-8"
    )
    (IMAGES_DIR / f"{final_slug}-diagram.svg").write_text(
        generate_diagram_svg(draft.get("diagram_steps", []), seo_title), encoding="utf-8"
    )

    if f"/images/{final_slug}-diagram.svg" not in body_md:
        body_md = f"![Workflow Architecture](/images/{final_slug}-diagram.svg)\n\n" + body_md

    astro_md = f"""---
title: "{safe_title}"
description: "{safe_desc}"
pubDate: {today}
pillar: "{target['pillar']}"
targetKeyword: "{target['keyword']}"
coverImage: "/images/{final_slug}-cover.svg"
faqSchema: '{safe_faq}'
---

{body_md}
"""

    if AUTO_PUBLISH:
        BLOG_DIR.mkdir(parents=True, exist_ok=True)
        (BLOG_DIR / f"{final_slug}.md").write_text(astro_md, encoding="utf-8")
        target["status"] = "Published"
        KEYWORDS_FILE.write_text(json.dumps(keywords, indent=2), encoding="utf-8")
        published.insert(0, {
            "title": seo_title,
            "url": f"{SITE_URL}/blog/{final_slug}",
            "keyword": target["keyword"],
            "pillar": target["pillar"],
            "date": today,
        })
        PUBLISHED_FILE.write_text(json.dumps(published, indent=2), encoding="utf-8")
        send_telegram(
            f"🚀 Auto-Published Live on HookAndFlow!\n\n"
            f"Title: {seo_title}\n"
            f"Words: {word_count}\n"
            f"URL: {SITE_URL}/blog/{final_slug}\n\n"
            f"Groq Critic: {critic[:250]}"
        )
        print(f"Auto-published {final_slug}.md")
    else:
        DRAFTS_DIR.mkdir(parents=True, exist_ok=True)
        (DRAFTS_DIR / f"{final_slug}.md").write_text(astro_md, encoding="utf-8")
        (DRAFTS_DIR / f"{final_slug}.meta.json").write_text(json.dumps({
            "kw_id": target["id"],
            "slug": final_slug,
            "title": seo_title,
            "keyword": target["keyword"],
            "pillar": target["pillar"],
            "date": today,
            "word_count": word_count,
            "critic": critic,
        }, indent=2), encoding="utf-8")
        target["status"] = "Draft_Ready"
        KEYWORDS_FILE.write_text(json.dumps(keywords, indent=2), encoding="utf-8")

        preview_url = f"https://github.com/{REPO_SLUG}/blob/main/agent/drafts/{final_slug}.md" if REPO_SLUG else f"agent/drafts/{final_slug}.md"
        approve_url = f"https://github.com/{REPO_SLUG}/actions/workflows/2-approve-and-publish.yml" if REPO_SLUG else "GitHub Actions -> 2-approve-and-publish"
        send_telegram(
            f"📝 New HookAndFlow Pro Draft Ready!\n\n"
            f"ID: {target['id']}\n"
            f"Title: {seo_title}\n"
            f"Keyword: {target['keyword']}\n"
            f"Words: {word_count} (+ Cover SVG & Workflow Diagram)\n\n"
            f"Groq Critic: {critic[:250]}\n\n"
            f"👀 Preview: {preview_url}\n"
            f"✅ 1-Tap Approve & Publish: {approve_url}"
        )
        print(f"Staged draft {final_slug}.md with cover + diagram SVGs")


def mode_publish() -> None:
    meta_files = sorted(DRAFTS_DIR.glob("*.meta.json"))
    if not meta_files:
        send_telegram("ℹ️ Koi pending draft nahi mila publish karne ke liye.")
        print("No pending drafts.")
        return

    meta_file = meta_files[0]
    meta = json.loads(meta_file.read_text(encoding="utf-8"))
    slug = meta["slug"]
    draft_md = DRAFTS_DIR / f"{slug}.md"
    if not draft_md.exists():
        raise FileNotFoundError(f"Missing draft markdown: {draft_md}")

    BLOG_DIR.mkdir(parents=True, exist_ok=True)
    (BLOG_DIR / f"{slug}.md").write_text(draft_md.read_text(encoding="utf-8"), encoding="utf-8")
    draft_md.unlink()
    meta_file.unlink()

    keywords = json.loads(KEYWORDS_FILE.read_text(encoding="utf-8"))
    for k in keywords:
        if k.get("id") == meta.get("kw_id") or k.get("slug") == slug:
            k["status"] = "Published"
    KEYWORDS_FILE.write_text(json.dumps(keywords, indent=2), encoding="utf-8")

    published = json.loads(PUBLISHED_FILE.read_text(encoding="utf-8"))
    published.insert(0, {
        "title": meta["title"],
        "url": f"{SITE_URL}/blog/{slug}",
        "keyword": meta["keyword"],
        "pillar": meta["pillar"],
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    })
    PUBLISHED_FILE.write_text(json.dumps(published, indent=2), encoding="utf-8")

    send_telegram(
        f"🚀 Published Live on HookAndFlow!\n\n"
        f"Title: {meta['title']}\n"
        f"URL: {SITE_URL}/blog/{slug}\n\n"
        f"Cloudflare 30 seconds mein live deploy kar dega!"
    )
    print(f"Published {slug}.md")


def mode_research() -> None:
    keywords = json.loads(KEYWORDS_FILE.read_text(encoding="utf-8"))
    existing = [k["keyword"] for k in keywords]
    research = tavily_search("n8n Make AI workflow automation new integrations errors pricing 2026 2027")
    prompt = f"""You are an SEO keyword strategist for HookAndFlow.com (US/UK/Canada No-Code & AI Workflow Automation).
Based on these live search trends, suggest 5 NEW low-competition, high-intent long-tail keywords that are NOT already in our list.

EXISTING KEYWORDS:
{json.dumps(existing[-30:])}

LIVE TRENDS:
{research}

Return ONLY valid JSON array of 5 objects with keys: keyword, pillar, intent, monetization_hook, slug."""
    raw = call_gemini(prompt, json_mode=True)
    new_items = json.loads(raw, strict=False)
    next_num = len(keywords) + 1
    added = []
    for item in new_items[:5]:
        entry = {
            "id": f"KW-{next_num:02d}",
            "keyword": item["keyword"],
            "pillar": item.get("pillar", "Pillar 3: AI Agent & LLM Workflows"),
            "intent": item.get("intent", "How-To"),
            "monetization_hook": item.get("monetization_hook", "Gumroad JSON pack"),
            "slug": item["slug"],
            "status": "Queued",
        }
        keywords.append(entry)
        added.append(entry["keyword"])
        next_num += 1
    KEYWORDS_FILE.write_text(json.dumps(keywords, indent=2), encoding="utf-8")
    bullet_list = "\n".join(f"- {k}" for k in added)
    send_telegram(f"🔎 5 New SEO Keywords Added to HookAndFlow Queue:\n\n{bullet_list}")
    print(f"Added {len(added)} new keywords.")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "write"
    if cmd == "write":
        mode_write()
    elif cmd == "publish":
        mode_publish()
    elif cmd == "research":
        mode_research()
    else:
        raise ValueError(f"Unknown mode: {cmd}")
