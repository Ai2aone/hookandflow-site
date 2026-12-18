#!/usr/bin/env python3
"""
HookAndFlow Autonomous SEO Blog Agent (GitHub Actions — $0 Forever, 7 GB RAM)
Modes:
  python3 agent/seo_agent.py write     -> Researches next queued keyword, writes SEO post, critic check, Telegram preview
  python3 agent/seo_agent.py publish   -> Publishes latest pending draft to src/content/blog/, updates internal links, notifies Telegram
  python3 agent/seo_agent.py research  -> Discovers 5 fresh low-competition keywords via Tavily + Gemini and appends to agent/keywords.json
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

SITE_URL = os.environ.get("SITE_URL", "https://hookandflow.com").rstrip("/")
GUMROAD_CTA_URL = os.environ.get("GUMROAD_CTA_URL", f"{SITE_URL}/blog")
AUTO_PUBLISH = os.environ.get("AUTO_PUBLISH", "false").lower() == "true"
REPO_SLUG = os.environ.get("GITHUB_REPOSITORY", "")


def http_json(url: str, payload: dict, headers: dict | None = None, timeout: int = 60) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req_headers = {"Content-Type": "application/json", "User-Agent": "HookAndFlow-Agent/1.0"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, data=data, headers=req_headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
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
            "parse_mode": "Markdown",
            "disable_web_page_preview": False,
        }, timeout=20)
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
    }, timeout=90)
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
                    "content": "You are a strict US tech blog editor. Review this SEO draft for fluff, unverified pricing, or AI cliches. Reply in 2 concise sentences starting with PASS or NEEDS_EDIT.",
                },
                {"role": "user", "content": draft_text[:6000]},
            ],
        },
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=45,
    )
    return res["choices"][0]["message"]["content"].strip()


def mode_write() -> None:
    keywords = json.loads(KEYWORDS_FILE.read_text(encoding="utf-8"))
    target = next((k for k in keywords if k.get("status") == "Queued"), None)
    if not target:
        send_telegram("⚠️ *HookAndFlow:* Koi `Queued` keyword nahi bacha! `3-weekly-keyword-research` run karein.")
        print("No queued keywords remaining.")
        return

    published = json.loads(PUBLISHED_FILE.read_text(encoding="utf-8"))
    internal_links = "\n".join(
        f"- [{p['title']}]({p['url']})" for p in published[:15]
    ) or "None yet."

    print(f"Researching keyword: {target['keyword']}")
    research = tavily_search(f"{target['keyword']} 2026 pricing limits guide")

    prompt = f"""You are a senior automation architect writing for HookAndFlow.com (US/UK/Canada solopreneurs & small teams).
Write a deeply researched, practical, 1,400-1,800 word SEO blog post in crisp US English.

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
  "slug": "{target['slug']}",
  "faq_json_ld": "Valid minified JSON-LD string for FAQPage with 3-4 Q&As",
  "markdown_body": "Full article in Markdown starting with an engaging intro (no H1, Astro renders H1 from title), at least one clean Markdown comparison table, step-by-step config/JSON code block where relevant, one subtle Monetization CTA callout box, and an FAQ section."
}}"""

    raw = call_gemini(prompt, json_mode=True)
    draft = json.loads(raw, strict=False)

    print("Waiting 15 seconds (free-tier rate-limit guard)...")
    time.sleep(15)
    critic = call_groq_critic(draft.get("markdown_body", ""))

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    slug = draft.get("slug") or target["slug"]
    safe_title = draft.get("seo_title", target["keyword"]).replace('"', '\"')
    safe_desc = draft.get("meta_description", "").replace('"', '\"')
    safe_faq = (draft.get("faq_json_ld") or "").replace("'", "''")
    word_count = len((draft.get("markdown_body") or "").split())

    astro_md = f"""---
title: "{safe_title}"
description: "{safe_desc}"
pubDate: {today}
pillar: "{target['pillar']}"
targetKeyword: "{target['keyword']}"
faqSchema: '{safe_faq}'
---

{draft.get('markdown_body', '')}
"""

    if AUTO_PUBLISH:
        BLOG_DIR.mkdir(parents=True, exist_ok=True)
        (BLOG_DIR / f"{slug}.md").write_text(astro_md, encoding="utf-8")
        target["status"] = "Published"
        KEYWORDS_FILE.write_text(json.dumps(keywords, indent=2), encoding="utf-8")
        published.insert(0, {
            "title": draft.get("seo_title", target["keyword"]),
            "url": f"{SITE_URL}/blog/{slug}",
            "keyword": target["keyword"],
            "pillar": target["pillar"],
            "date": today,
        })
        PUBLISHED_FILE.write_text(json.dumps(published, indent=2), encoding="utf-8")
        send_telegram(
            f"🚀 *Auto-Published Live on HookAndFlow!*\n\n"
            f"*Title:* {draft.get('seo_title')}\n"
            f"*Words:* {word_count}\n"
            f"*URL:* {SITE_URL}/blog/{slug}\n\n"
            f"*Groq Critic:* {critic[:250]}"
        )
        print(f"Auto-published {slug}.md")
    else:
        DRAFTS_DIR.mkdir(parents=True, exist_ok=True)
        draft_path = DRAFTS_DIR / f"{slug}.md"
        draft_path.write_text(astro_md, encoding="utf-8")
        meta_path = DRAFTS_DIR / f"{slug}.meta.json"
        meta_path.write_text(json.dumps({
            "kw_id": target["id"],
            "slug": slug,
            "title": draft.get("seo_title", target["keyword"]),
            "keyword": target["keyword"],
            "pillar": target["pillar"],
            "date": today,
            "word_count": word_count,
            "critic": critic,
        }, indent=2), encoding="utf-8")
        target["status"] = "Draft_Ready"
        KEYWORDS_FILE.write_text(json.dumps(keywords, indent=2), encoding="utf-8")

        preview_url = f"https://github.com/{REPO_SLUG}/blob/main/agent/drafts/{slug}.md" if REPO_SLUG else f"agent/drafts/{slug}.md"
        approve_url = f"https://github.com/{REPO_SLUG}/actions/workflows/2-approve-and-publish.yml" if REPO_SLUG else "GitHub Actions -> 2-approve-and-publish"
        send_telegram(
            f"📝 *New HookAndFlow SEO Draft Ready!*\n\n"
            f"*ID:* `{target['id']}`\n"
            f"*Title:* {draft.get('seo_title')}\n"
            f"*Keyword:* {target['keyword']}\n"
            f"*Words:* {word_count}\n\n"
            f"*Groq Critic:* {critic[:250]}\n\n"
            f"👀 *Preview Draft:* {preview_url}\n"
            f"✅ *1-Tap Approve & Publish:* {approve_url}"
        )
        print(f"Staged draft {draft_path}")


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
        f"🚀 *Published Live on HookAndFlow!*\n\n"
        f"*Title:* {meta['title']}\n"
        f"*URL:* {SITE_URL}/blog/{slug}\n\n"
        f"Cloudflare Pages 30 seconds mein live deploy kar dega!"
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
    new_items = json.loads(raw)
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
    send_telegram(f"🔎 *5 New SEO Keywords Added to HookAndFlow Queue:*\n\n{bullet_list}")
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
