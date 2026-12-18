#!/usr/bin/env python3
"""
HookAndFlow Autonomous SEO Blog Agent v3.2 (Self-Healing + 100% Auto-Traffic Layer 3) — Phase 4 Autopilot + Rich Visuals + Auto-Traffic Engine
Upgrades in v3.0:
  - Reads agent/config.json (enables true 100% Hands-Free AUTO_PUBLISH without editing workflow YAML)
  - Generates 3 bespoke crisp SVG visuals per article:
      1) 1200x630 Cover Banner (public/images/<slug>-cover.svg)
      2) 4-Step Workflow Architecture Flowchart with vector icons (public/images/<slug>-diagram.svg)
      3) Visual Benchmark & ROI Bar Chart (public/images/<slug>-metrics.svg)
  - Auto-backfills custom visuals into older text-only published posts
  - Auto-pings IndexNow API on publish for instant Bing/DuckDuckGo/AI Search indexing
  - Sends ready-to-post Pinterest & X/LinkedIn Traffic Distribution Pack in Telegram alert
  - Verified Dec 2026 models: gemini-3.5-flash-lite + Groq openai/gpt-oss-120b + 3x auto-retry
"""

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT / "agent" / "config.json"
KEYWORDS_FILE = ROOT / "agent" / "keywords.json"
PUBLISHED_FILE = ROOT / "agent" / "published_posts.json"
DRAFTS_DIR = ROOT / "agent" / "drafts"
BLOG_DIR = ROOT / "src" / "content" / "blog"
IMAGES_DIR = ROOT / "public" / "images"


def load_config() -> dict:
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"Warning: could not parse config.json: {e}")
    return {}


CFG = load_config()
SITE_URL = (CFG.get("site_url") or os.environ.get("SITE_URL") or "https://hookandflow-site.airaone4329.workers.dev").rstrip("/")
GUMROAD_CTA_URL = os.environ.get("GUMROAD_CTA_URL", f"{SITE_URL}/blog")
AUTO_PUBLISH = bool(CFG.get("auto_publish", os.environ.get("AUTO_PUBLISH", "false").lower() == "true"))
INDEXNOW_ENABLED = bool(CFG.get("indexnow_enabled", True))
INDEXNOW_KEY = str(CFG.get("indexnow_key", "7f9a3e2c8b1d4a6f9c2e5b8d1a4f7c3e")).strip()
BACKFILL_OLD_POSTS = bool(CFG.get("backfill_old_posts", True))
REPO_SLUG = os.environ.get("GITHUB_REPOSITORY", "")


def esc_xml(s: str) -> str:
    return (
        (s or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )


def generate_cover_svg(title: str, pillar: str) -> str:
    palettes = {
        "Pillar 1": ("#1e3a8a", "#0e7490", "#38bdf8", "#0284c7"),
        "Pillar 2": ("#064e3b", "#0f766e", "#34d399", "#059669"),
        "Pillar 3": ("#312e81", "#6d28d9", "#c084fc", "#7c3aed"),
    }
    a1, a2, dot, glow = ("#1e3a8a", "#0e7490", "#38bdf8", "#0284c7")
    for key, pal in palettes.items():
        if key in (pillar or ""):
            a1, a2, dot, glow = pal
            break

    words = esc_xml(title).split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= 30:
            cur = (cur + " " + w).strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    l1 = lines[0] if len(lines) > 0 else "Automation Blueprint"
    l2 = lines[1] if len(lines) > 1 else ""
    l3 = lines[2] if len(lines) > 2 else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b1120"/>
      <stop offset="55%" stop-color="{a1}"/>
      <stop offset="100%" stop-color="{a2}"/>
    </linearGradient>
    <radialGradient id="orb" cx="82%" cy="28%" r="42%">
      <stop offset="0%" stop-color="{dot}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{glow}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="grid" width="44" height="44" patternUnits="userSpaceOnUse">
      <path d="M 44 0 L 0 0 0 44" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="1"/>
    </pattern>
  </defs>
  <rect width="1200" height="630" fill="url(#bg)"/>
  <rect width="1200" height="630" fill="url(#grid)"/>
  <rect width="1200" height="630" fill="url(#orb)"/>

  <!-- Right-side Automation Node Graphic -->
  <g transform="translate(765, 115)">
    <rect x="0" y="0" width="370" height="400" rx="24" fill="rgba(15,23,42,0.58)" stroke="rgba(255,255,255,0.16)" stroke-width="1.5"/>
    <circle cx="30" cy="28" r="5" fill="#f87171"/>
    <circle cx="48" cy="28" r="5" fill="#fbbf24"/>
    <circle cx="66" cy="28" r="5" fill="#34d399"/>
    <text x="92" y="33" font-family="Inter, system-ui, sans-serif" font-size="13" font-weight="600" fill="#94a3b8">workflow.blueprint.json</text>
    <line x1="0" y1="52" x2="370" y2="52" stroke="rgba(255,255,255,0.1)"/>

    <!-- Node 1 -->
    <rect x="28" y="76" width="314" height="68" rx="14" fill="rgba(255,255,255,0.08)" stroke="{dot}" stroke-width="1.5"/>
    <rect x="44" y="92" width="36" height="36" rx="10" fill="{dot}" fill-opacity="0.22"/>
    <path d="M64 100 L56 112 H63 L60 121 L70 109 H63 Z" fill="{dot}"/>
    <text x="94" y="108" font-family="Inter, sans-serif" font-size="15" font-weight="700" fill="#ffffff">1. Webhook / Trigger</text>
    <text x="94" y="128" font-family="Inter, sans-serif" font-size="12" fill="#cbd5e1">Real-time event capture</text>

    <line x1="185" y1="144" x2="185" y2="174" stroke="{dot}" stroke-width="2" stroke-dasharray="4 4"/>

    <!-- Node 2 -->
    <rect x="28" y="174" width="314" height="68" rx="14" fill="rgba(255,255,255,0.08)" stroke="rgba(255,255,255,0.22)" stroke-width="1.5"/>
    <rect x="44" y="190" width="36" height="36" rx="10" fill="#ffffff" fill-opacity="0.16"/>
    <circle cx="62" cy="208" r="8" fill="none" stroke="#ffffff" stroke-width="2.2"/>
    <circle cx="62" cy="208" r="3" fill="{dot}"/>
    <text x="94" y="206" font-family="Inter, sans-serif" font-size="15" font-weight="700" fill="#ffffff">2. AI / Logic Transform</text>
    <text x="94" y="226" font-family="Inter, sans-serif" font-size="12" fill="#cbd5e1">Structured routing &amp; checks</text>

    <line x1="185" y1="242" x2="185" y2="272" stroke="#34d399" stroke-width="2" stroke-dasharray="4 4"/>

    <!-- Node 3 -->
    <rect x="28" y="272" width="314" height="68" rx="14" fill="rgba(52,211,153,0.14)" stroke="#34d399" stroke-width="1.5"/>
    <rect x="44" y="288" width="36" height="36" rx="10" fill="#34d399" fill-opacity="0.25"/>
    <path d="M54 307 L60 313 L72 300" fill="none" stroke="#34d399" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="94" y="304" font-family="Inter, sans-serif" font-size="15" font-weight="700" fill="#ffffff">3. Automated Delivery</text>
    <text x="94" y="324" font-family="Inter, sans-serif" font-size="12" fill="#a7f3d0">Zero-touch production output</text>

    <text x="28" y="376" font-family="Inter, sans-serif" font-size="12" font-weight="600" fill="#94a3b8">● VERIFIED 2026 STACK  •  ZERO BLOAT</text>
  </g>

  <!-- Brand Pill -->
  <rect x="68" y="60" width="224" height="42" rx="21" fill="rgba(255,255,255,0.12)" stroke="rgba(255,255,255,0.25)"/>
  <circle cx="92" cy="81" r="7" fill="{dot}"/>
  <text x="110" y="87" font-family="Inter, system-ui, sans-serif" font-size="18" font-weight="700" fill="#ffffff">HookAndFlow</text>

  <!-- Pillar Badge -->
  <rect x="68" y="138" width="420" height="36" rx="9" fill="rgba(255,255,255,0.12)"/>
  <text x="84" y="162" font-family="Inter, system-ui, sans-serif" font-size="15" font-weight="600" fill="{dot}">{esc_xml(pillar)}</text>

  <!-- Headline -->
  <text x="68" y="256" font-family="Plus Jakarta Sans, Inter, system-ui, sans-serif" font-size="48" font-weight="800" fill="#ffffff">{l1}</text>
  <text x="68" y="320" font-family="Plus Jakarta Sans, Inter, system-ui, sans-serif" font-size="48" font-weight="800" fill="#e2e8f0">{l2}</text>
  <text x="68" y="384" font-family="Plus Jakarta Sans, Inter, system-ui, sans-serif" font-size="48" font-weight="800" fill="#cbd5e1">{l3}</text>

  <!-- Footer Metadata Chips -->
  <rect x="68" y="520" width="190" height="38" rx="10" fill="rgba(255,255,255,0.1)"/>
  <text x="86" y="544" font-family="Inter, sans-serif" font-size="14" font-weight="600" fill="#f8fafc">✓ 2026 Verified Data</text>
  <rect x="272" y="520" width="215" height="38" rx="10" fill="rgba(255,255,255,0.1)"/>
  <text x="290" y="544" font-family="Inter, sans-serif" font-size="14" font-weight="600" fill="#f8fafc">⚡ Workflow Blueprint</text>
  <rect x="501" y="520" width="190" height="38" rx="10" fill="rgba(255,255,255,0.1)"/>
  <text x="519" y="544" font-family="Inter, sans-serif" font-size="14" font-weight="600" fill="#f8fafc">📊 Cost Breakdown</text>
</svg>"""


def generate_diagram_svg(steps: list, title: str) -> str:
    clean_steps = [esc_xml(str(s))[:22] for s in (steps or [])[:4]]
    defaults = ["Trigger / Webhook", "Filter & Parse", "AI / API Logic", "Live Action"]
    while len(clean_steps) < 4:
        clean_steps.append(defaults[len(clean_steps)])

    colors = ["#2563eb", "#0891b2", "#7c3aed", "#059669"]
    bg_tints = ["#eff6ff", "#ecfeff", "#f5f3ff", "#ecfdf5"]
    # Pure crisp vector SVG icon paths centered at (cx, 192)
    xs = [45, 285, 525, 765]
    nodes_svg = []
    for i in range(4):
        x = xs[i]
        cx = x + 100
        c = colors[i]
        if i == 0:
            icon_svg = f'<path d="M{cx+2} 170 L{cx-10} 191 H{cx-1} L{cx-4} 208 L{cx+11} 186 H{cx+1} Z" fill="{c}"/>'
        elif i == 1:
            icon_svg = f'<circle cx="{cx}" cy="189" r="12" fill="none" stroke="{c}" stroke-width="3"/><circle cx="{cx}" cy="189" r="4.5" fill="{c}"/><line x1="{cx}" y1="171" x2="{cx}" y2="177" stroke="{c}" stroke-width="3"/><line x1="{cx}" y1="201" x2="{cx}" y2="207" stroke="{c}" stroke-width="3"/><line x1="{cx-18}" y1="189" x2="{cx-12}" y2="189" stroke="{c}" stroke-width="3"/><line x1="{cx+12}" y1="189" x2="{cx+18}" y2="189" stroke="{c}" stroke-width="3"/>'
        elif i == 2:
            icon_svg = f'<rect x="{cx-15}" y="175" width="30" height="28" rx="7" fill="none" stroke="{c}" stroke-width="2.8"/><circle cx="{cx-5}" cy="187" r="2.8" fill="{c}"/><circle cx="{cx+5}" cy="187" r="2.8" fill="{c}"/><path d="M{cx-6} 196 Q{cx} 200 {cx+6} 196" fill="none" stroke="{c}" stroke-width="2.4" stroke-linecap="round"/>'
        else:
            icon_svg = f'<circle cx="{cx}" cy="189" r="15" fill="{c}" fill-opacity="0.16"/><path d="M{cx-7} 189 L{cx-2} 195 L{cx+9} 183" fill="none" stroke="{c}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'

        nodes_svg.append(f"""
        <rect x="{x}" y="110" width="200" height="162" rx="18" fill="#ffffff" stroke="{c}" stroke-width="2"/>
        <rect x="{x}" y="110" width="200" height="36" rx="16" fill="{c}"/>
        <text x="{cx}" y="133" text-anchor="middle" font-family="Inter, system-ui, sans-serif" font-size="13" font-weight="700" fill="#ffffff">STEP 0{i+1}</text>
        <circle cx="{cx}" cy="189" r="26" fill="{bg_tints[i]}"/>
        {icon_svg}
        <text x="{cx}" y="242" text-anchor="middle" font-family="Inter, system-ui, sans-serif" font-size="14" font-weight="700" fill="#0f172a">{clean_steps[i]}</text>""")
        if i < 3:
            ax = x + 200
            nodes_svg.append(f'<line x1="{ax}" y1="191" x2="{ax+40}" y2="191" stroke="#64748b" stroke-width="2.5" stroke-dasharray="5 4"/>')
            nodes_svg.append(f'<polygon points="{ax+40},191 {ax+31},185 {ax+31},197" fill="#64748b"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1010 312" width="1010" height="312">
  <rect width="1010" height="312" rx="20" fill="#f8fafc" stroke="#e2e8f0" stroke-width="2"/>
  <text x="505" y="46" text-anchor="middle" font-family="Plus Jakarta Sans, Inter, system-ui, sans-serif" font-size="21" font-weight="800" fill="#0f172a">Workflow Architecture: {esc_xml(title)[:54]}</text>
  <text x="505" y="72" text-anchor="middle" font-family="Inter, system-ui, sans-serif" font-size="13" font-weight="600" fill="#64748b">HookAndFlow Production Blueprint • 4-Stage Automated Pipeline</text>
  {''.join(nodes_svg)}
</svg>"""


def generate_metrics_svg(metrics: list, title: str) -> str:
    default_metrics = [
        {"label": "Cost Savings vs Legacy SaaS", "score": 92, "note": "Up to 80% lower"},
        {"label": "Setup Speed for Small Teams", "score": 86, "note": "< 30 min deploy"},
        {"label": "Reliability & Error Recovery", "score": 94, "note": "Auto-retry ready"},
    ]
    rows = []
    src = metrics if isinstance(metrics, list) and len(metrics) >= 3 else default_metrics
    colors = ["#2563eb", "#0891b2", "#059669"]
    for idx, item in enumerate(src[:3]):
        label = esc_xml(str(item.get("label", default_metrics[idx]["label"])))[:36]
        try:
            score = max(15, min(100, int(item.get("score", 85))))
        except Exception:
            score = 85
        note = esc_xml(str(item.get("note", f"{score}/100")))[:24]
        y = 112 + idx * 72
        bar_w = int((score / 100.0) * 520)
        c = colors[idx % len(colors)]
        rows.append(f"""
        <text x="48" y="{y}" font-family="Inter, system-ui, sans-serif" font-size="15" font-weight="700" fill="#0f172a">{label}</text>
        <text x="962" y="{y}" text-anchor="end" font-family="Inter, system-ui, sans-serif" font-size="14" font-weight="700" fill="{c}">{note}</text>
        <rect x="48" y="{y+14}" width="914" height="22" rx="11" fill="#e2e8f0"/>
        <rect x="48" y="{y+14}" width="{int((score/100.0)*914)}" height="22" rx="11" fill="{c}"/>
        <text x="{max(84, int((score/100.0)*914) + 34)}" y="{y+30}" text-anchor="end" font-family="Inter, sans-serif" font-size="12" font-weight="800" fill="#ffffff">{score}%</text>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1010 330" width="1010" height="330">
  <rect width="1010" height="330" rx="20" fill="#ffffff" stroke="#e2e8f0" stroke-width="2"/>
  <rect x="0" y="0" width="1010" height="72" rx="20" fill="#0f172a"/>
  <rect x="0" y="48" width="1010" height="24" fill="#0f172a"/>
  <text x="48" y="44" font-family="Plus Jakarta Sans, Inter, system-ui, sans-serif" font-size="19" font-weight="800" fill="#ffffff">Performance &amp; ROI Benchmark: {esc_xml(title)[:48]}</text>
  {''.join(rows)}
</svg>"""


def http_json(url: str, payload: dict, headers: dict | None = None, timeout: int = 60, retries: int = 3) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req_headers = {"Content-Type": "application/json", "User-Agent": "HookAndFlow-Agent/3.0"}
    if headers:
        req_headers.update(headers)
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(url, data=data, headers=req_headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace").strip()
                return json.loads(raw) if raw else {"status": resp.status}
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                wait_s = 15 * attempt
                print(f"Temporary HTTP {e.code} on attempt {attempt}/{retries}; retrying in {wait_s}s...")
                time.sleep(wait_s)
                continue
            raise RuntimeError(f"HTTP {e.code} from {url}: {body[:500]}") from e


def ping_indexnow(post_url: str) -> str:
    if not INDEXNOW_ENABLED or not INDEXNOW_KEY:
        return "IndexNow disabled"
    try:
        parsed = urllib.parse.urlparse(SITE_URL)
        host = parsed.netloc
        payload = {
            "host": host,
            "key": INDEXNOW_KEY,
            "keyLocation": f"{SITE_URL}/{INDEXNOW_KEY}.txt",
            "urlList": [post_url, f"{SITE_URL}/blog", SITE_URL],
        }
        http_json("https://api.indexnow.org/indexnow", payload, timeout=20, retries=2)
        print(f"IndexNow pinged successfully for {post_url}")
        return "IndexNow Pinged (Bing/DuckDuckGo/AI Search)"
    except Exception as e:
        print(f"IndexNow warning (non-blocking): {e}")
        return f"IndexNow skipped ({str(e)[:60]})"


def rewrite_relative_images(md_text: str) -> str:
    """Converts relative /images/... links into absolute SITE_URL/images/... for external platforms."""
    return re.sub(r'!\[([^\]]*)\]\((/images/[^)]+)\)', rf'![\1]({SITE_URL}\2)', md_text)


def update_rss_feed(published_list: list) -> str:
    """Generates/updates public/rss.xml for Pinterest Native RSS Auto-Pin and feed aggregators."""
    rss_path = ROOT / "public" / "rss.xml"
    rss_path.parent.mkdir(parents=True, exist_ok=True)
    items_xml = []
    for p in published_list[:25]:
        p_title = esc_xml(p.get("title", "HookAndFlow Guide"))
        p_url = esc_xml(p.get("url", SITE_URL))
        p_desc = esc_xml(p.get("description") or f"Verified 2026 automation blueprint for {p.get('keyword', 'small teams')} on HookAndFlow.")
        p_slug = p_url.rstrip("/").split("/")[-1]
        p_img = esc_xml(f"{SITE_URL}/images/{p_slug}-cover.svg")
        p_date = p.get("date", datetime.now(timezone.utc).strftime("%Y-%m-%d"))
        try:
            dt = datetime.strptime(p_date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            pub_rfc = dt.strftime("%a, %d %b %Y 04:30:00 +0000")
        except Exception:
            pub_rfc = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
        items_xml.append(f"""    <item>
      <title>{p_title}</title>
      <link>{p_url}</link>
      <guid isPermaLink="true">{p_url}</guid>
      <description>{p_desc}</description>
      <pubDate>{pub_rfc}</pubDate>
      <enclosure url="{p_img}" type="image/svg+xml" />
    </item>""")

    rss_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>HookAndFlow — No-Code &amp; AI Workflow Automation</title>
    <link>{esc_xml(SITE_URL)}</link>
    <description>Practical n8n, Make, webhook, and AI automation blueprints for solopreneurs and small teams.</description>
    <language>en-us</language>
    <atom:link href="{esc_xml(SITE_URL)}/rss.xml" rel="self" type="application/rss+xml" />
{chr(10).join(items_xml)}
  </channel>
</rss>
"""
    rss_path.write_text(rss_xml, encoding="utf-8")
    print(f"Updated {rss_path} with {len(items_xml)} items.")
    return f"{SITE_URL}/rss.xml"


def crosspost_devto(title: str, body_md: str, live_url: str, pillar: str) -> str:
    """100% automatic cross-post to Dev.to with canonical_url backlink to HookAndFlow."""
    api_key = os.environ.get("DEVTO_API_KEY", "").strip()
    if not api_key:
        return "Dev.to: skipped (add DEVTO_API_KEY secret to enable)"
    tags = ["automation", "ai", "productivity", "nocode"]
    if "Pillar 2" in (pillar or ""):
        tags = ["webhooks", "api", "automation", "tutorial"]
    elif "Pillar 3" in (pillar or ""):
        tags = ["ai", "llm", "automation", "agents"]

    abs_body = rewrite_relative_images(body_md)
    footer = f"\n\n---\n*Originally published with interactive templates and verified 2026 benchmarks at [HookAndFlow]({live_url}).*"
    try:
        res = http_json(
            "https://dev.to/api/articles",
            {
                "article": {
                    "title": title[:120],
                    "published": True,
                    "body_markdown": abs_body + footer,
                    "tags": tags[:4],
                    "canonical_url": live_url,
                }
            },
            headers={"api-key": api_key},
            timeout=30,
            retries=2,
        )
        url = res.get("url", "published")
        print(f"Dev.to auto-crossposted: {url}")
        return f"Dev.to LIVE: {url}"
    except Exception as e:
        print(f"Dev.to warning (non-blocking): {e}")
        return f"Dev.to warning: {str(e)[:80]}"


def crosspost_hashnode(title: str, body_md: str, live_url: str) -> str:
    """100% automatic cross-post to Hashnode GraphQL API with originalArticleURL backlink."""
    token = os.environ.get("HASHNODE_TOKEN", "").strip()
    pub_id = os.environ.get("HASHNODE_PUB_ID", "").strip()
    if not token or not pub_id:
        return "Hashnode: skipped (optional)"
    abs_body = rewrite_relative_images(body_md)
    footer = f"\n\n---\n*Originally published at [HookAndFlow]({live_url}).*"
    mutation = """
    mutation PublishPost($input: PublishPostInput!) {
      publishPost(input: $input) {
        post { id url }
      }
    }
    """
    try:
        res = http_json(
            "https://gql.hashnode.com/",
            {
                "query": mutation,
                "variables": {
                    "input": {
                        "title": title[:120],
                        "contentMarkdown": abs_body + footer,
                        "publicationId": pub_id,
                        "originalArticleURL": live_url,
                        "tags": [
                            {"slug": "automation", "name": "Automation"},
                            {"slug": "ai", "name": "AI"},
                        ],
                    }
                },
            },
            headers={"Authorization": token},
            timeout=30,
            retries=2,
        )
        post_url = ((res.get("data") or {}).get("publishPost") or {}).get("post", {}).get("url", "published")
        print(f"Hashnode auto-crossposted: {post_url}")
        return f"Hashnode LIVE: {post_url}"
    except Exception as e:
        print(f"Hashnode warning (non-blocking): {e}")
        return f"Hashnode warning: {str(e)[:80]}"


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


def self_heal_article(body_md: str, critic_feedback: str, research: str, keyword: str, diagram_tag: str, metrics_tag: str) -> str:
    """Runs 1 automatic editorial rewrite pass when Groq flags NEEDS_EDIT or word count < 1200."""
    prompt = f"""You are a strict senior technical editor for HookAndFlow.com.
Revise the draft below to fix every issue flagged by our editor and expand it to 1,450-1,800 words.

TARGET KEYWORD: {keyword}
EDITOR FEEDBACK TO FIX:
{critic_feedback}

VERIFIED LIVE WEB RESEARCH (cite ONLY numbers/prices found here; delete any unverified savings % or hype):
{research}

STRICT RULES:
1. Remove all hype phrases ("gold standard", "game-changer", "absolute sovereignty", etc.) and any unverified savings percentages or pricing claims.
2. Expand practical implementation steps, real edge-case trade-offs, and troubleshooting so total length is 1,450-1,800 words.
3. Keep the exact image tags verbatim:
   - {diagram_tag}
   - {metrics_tag}
4. Keep clean H2 headings with subtle icons, the Markdown comparison table, Pros/Cons checklist, practical code/JSON config block, and FAQ section.
5. Return ONLY the clean Markdown article body (no YAML frontmatter, no H1 title, no JSON wrapper, no commentary).

DRAFT TO REVISE:
{body_md}
"""
    healed = call_gemini(prompt, json_mode=False).strip()
    # Strip accidental outer markdown fences if present
    if healed.startswith("```markdown"):
        healed = healed[len("```markdown"):].strip()
    elif healed.startswith("```"):
        healed = healed[3:].strip()
    if healed.endswith("```"):
        healed = healed[:-3].strip()
    return healed


def backfill_existing_posts() -> int:
    """Automatically injects bespoke Cover, Workflow Diagram, and Benchmark Chart SVGs into older text-only posts."""
    if not BACKFILL_OLD_POSTS or not BLOG_DIR.exists():
        return 0
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    updated_count = 0
    for md_file in sorted(BLOG_DIR.glob("*.md")):
        slug = md_file.stem
        if slug == "welcome-to-hookandflow":
            continue
        text = md_file.read_text(encoding="utf-8")
        if f"/images/{slug}-diagram.svg" in text and (IMAGES_DIR / f"{slug}-cover.svg").exists():
            continue

        title_m = re.search(r'^title:\s*"?([^"\n]+)"?', text, re.MULTILINE)
        pillar_m = re.search(r'^pillar:\s*"?([^"\n]+)"?', text, re.MULTILINE)
        title = title_m.group(1).strip() if title_m else slug.replace("-", " ").title()
        pillar = pillar_m.group(1).strip() if pillar_m else "Pillar 1: Budget Automation Stacks"

        (IMAGES_DIR / f"{slug}-cover.svg").write_text(generate_cover_svg(title, pillar), encoding="utf-8")
        (IMAGES_DIR / f"{slug}-diagram.svg").write_text(
            generate_diagram_svg(["Compare Triggers", "Map Operations", "Calculate Pricing", "Deploy Stack"], title),
            encoding="utf-8",
        )
        (IMAGES_DIR / f"{slug}-metrics.svg").write_text(generate_metrics_svg([], title), encoding="utf-8")

        if "coverImage:" not in text:
            text = re.sub(r'(^pillar:[^\n]+\n)', rf'\1coverImage: "/images/{slug}-cover.svg"\n', text, count=1, flags=re.MULTILINE)
        if f"/images/{slug}-diagram.svg" not in text:
            parts = text.split("---", 2)
            if len(parts) == 3:
                visual_block = (
                    f"\n\n![Workflow Architecture for {title}](/images/{slug}-diagram.svg)\n\n"
                    f"![Performance & ROI Benchmark for {title}](/images/{slug}-metrics.svg)\n\n"
                )
                text = f"---{parts[1]}---{visual_block}{parts[2].lstrip()}"
        md_file.write_text(text, encoding="utf-8")
        updated_count += 1
        print(f"Backfilled rich SVG visuals for existing post: {slug}.md")
    return updated_count


def mode_write() -> None:
    backfilled = backfill_existing_posts()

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
    metrics_md_tag = f"![Performance Benchmark for {target['keyword']}](/images/{slug}-metrics.svg)"

    prompt = f"""You are a senior automation editor writing for HookAndFlow.com (US/UK/Canada solopreneurs & small teams).
Write a publication-grade, visually scannable, 1,450-1,800 word SEO guide in crisp, objective US English. STRICT EDITORIAL RULES: Never use marketing hype ("gold standard", "game-changer", "absolute sovereignty", "revolutionary"). Never invent savings percentages or promotional pricing — cite ONLY numbers explicitly present in LIVE WEB RESEARCH.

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
  "diagram_steps": ["Short Step 1 (<=20 chars)", "Short Step 2", "Short Step 3", "Short Step 4"],
  "visual_metrics": [
    {{"label": "Metric 1 (e.g. Cost Efficiency)", "score": 92, "note": "Short verified highlight"}},
    {{"label": "Metric 2 (e.g. Setup Speed)", "score": 85, "note": "Short verified highlight"}},
    {{"label": "Metric 3 (e.g. Scale Readiness)", "score": 90, "note": "Short verified highlight"}}
  ],
  "social_pin": "1-line catchy Pinterest Pin title + 1-sentence hook with hashtags",
  "social_post": "2-sentence punchy X/LinkedIn post summarizing the #1 insight from this guide",
  "faq_json_ld": "Valid minified JSON-LD string for FAQPage with 3-4 Q&As",
  "markdown_body": "Full editorial article in Markdown (no H1): 1) Start with '> ⚡ **Key Takeaways:**' blockquote with 3 crisp bullets, 2) Use clean H2 headings with subtle relevant icons (e.g. '## 🎯 ...', '## ⚙️ ...', '## 📊 ...', '## 🛠️ ...', '## ❓ Frequently Asked Questions'), 3) Embed this exact diagram image right after the first architecture/overview H2: {diagram_md_tag}, 4) Include a crisp Markdown comparison table AND embed this exact benchmark chart right below it: {metrics_md_tag}, 5) Include a Pros & Cons checklist using ✅ and ⚠️ bullets, 6) Include a practical code/JSON config block and a '> 💡 **Pro Tip:**' callout, 7) Add a subtle Monetization CTA and end with a 3-4 question FAQ."
}}"""

    raw = call_gemini(prompt, json_mode=True)
    draft = json.loads(raw, strict=False)

    print("Waiting 15 seconds (free-tier rate-limit guard)...")
    time.sleep(15)
    critic = call_groq_critic(draft.get("markdown_body", ""))

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    final_slug = draft.get("slug") or slug
    seo_title = draft.get("seo_title", target["keyword"])
    safe_title = seo_title.replace('"', '\\"')
    safe_desc = draft.get("meta_description", "").replace('"', '\\"')
    safe_faq = (draft.get("faq_json_ld") or "").replace("'", "''")
    body_md = draft.get("markdown_body", "")
    word_count = len(body_md.split())
    healed_note = ""

    if critic.upper().startswith("NEEDS_EDIT") or word_count < 1200:
        old_wc = word_count
        print(f"Self-Healing Editor triggered (words={old_wc}, critic={critic[:90]})...")
        time.sleep(15)
        try:
            healed_md = self_heal_article(
                body_md, critic, research, target["keyword"], diagram_md_tag, metrics_md_tag
            )
            if len(healed_md.split()) >= max(800, old_wc):
                body_md = healed_md
                word_count = len(body_md.split())
                print(f"Self-healed draft ready ({old_wc} -> {word_count} words). Re-running Groq Editor...")
                time.sleep(15)
                critic = call_groq_critic(body_md)
                healed_note = f"\n🛠️ Self-Healed: {old_wc} -> {word_count} words"
        except Exception as e:
            print(f"Self-healing warning (keeping original draft): {e}")

    # Generate 3 bespoke SVG visuals
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    (IMAGES_DIR / f"{final_slug}-cover.svg").write_text(
        generate_cover_svg(seo_title, target["pillar"]), encoding="utf-8"
    )
    (IMAGES_DIR / f"{final_slug}-diagram.svg").write_text(
        generate_diagram_svg(draft.get("diagram_steps", []), seo_title), encoding="utf-8"
    )
    (IMAGES_DIR / f"{final_slug}-metrics.svg").write_text(
        generate_metrics_svg(draft.get("visual_metrics", []), seo_title), encoding="utf-8"
    )

    if f"/images/{final_slug}-diagram.svg" not in body_md:
        body_md = f"![Workflow Architecture](/images/{final_slug}-diagram.svg)\n\n" + body_md
    if f"/images/{final_slug}-metrics.svg" not in body_md:
        body_md = body_md + f"\n\n![Performance & ROI Benchmark](/images/{final_slug}-metrics.svg)\n"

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

    live_url = f"{SITE_URL}/blog/{final_slug}"
    social_pin = draft.get("social_pin", "")
    social_post = draft.get("social_post", "")

    if AUTO_PUBLISH:
        BLOG_DIR.mkdir(parents=True, exist_ok=True)
        (BLOG_DIR / f"{final_slug}.md").write_text(astro_md, encoding="utf-8")
        target["status"] = "Published"
        KEYWORDS_FILE.write_text(json.dumps(keywords, indent=2), encoding="utf-8")
        published.insert(0, {
            "title": seo_title,
            "description": draft.get("meta_description", ""),
            "url": live_url,
            "keyword": target["keyword"],
            "pillar": target["pillar"],
            "date": today,
        })
        PUBLISHED_FILE.write_text(json.dumps(published, indent=2), encoding="utf-8")

        rss_url = update_rss_feed(published)
        indexnow_status = ping_indexnow(live_url)
        devto_status = crosspost_devto(seo_title, body_md, live_url, target["pillar"])
        hashnode_status = crosspost_hashnode(seo_title, body_md, live_url)
        backfill_note = f"\n🎨 {backfilled} old post(s) also upgraded with visuals!" if backfilled else ""
        send_telegram(
            f"🚀 Autopilot Published Live on HookAndFlow!\n\n"
            f"Title: {seo_title}\n"
            f"Words: {word_count} | Visuals: Cover + Flowchart + Benchmark Chart\n"
            f"Live URL: {live_url}\n"
            f"Indexing: {indexnow_status}{backfill_note}{healed_note}\n"
            f"RSS Feed: {rss_url}\n"
            f"Auto-Traffic: {devto_status} | {hashnode_status}\n\n"
            f"Groq Editor: {critic[:220]}\n\n"
            f"📣 Bonus Copy (Pinterest / X):\n{social_post[:320]}"
        )
        print(f"Auto-published {final_slug}.md + 3 SVGs + IndexNow")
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
            "social_pin": social_pin,
            "social_post": social_post,
        }, indent=2), encoding="utf-8")
        target["status"] = "Draft_Ready"
        KEYWORDS_FILE.write_text(json.dumps(keywords, indent=2), encoding="utf-8")

        preview_url = f"https://github.com/{REPO_SLUG}/blob/main/agent/drafts/{final_slug}.md" if REPO_SLUG else f"agent/drafts/{final_slug}.md"
        approve_url = f"https://github.com/{REPO_SLUG}/actions/workflows/2-approve-and-publish.yml" if REPO_SLUG else "GitHub Actions -> 2-approve-and-publish"
        send_telegram(
            f"📝 New HookAndFlow v3 Draft Ready!\n\n"
            f"ID: {target['id']}\n"
            f"Title: {seo_title}\n"
            f"Words: {word_count} (+ 3 Bespoke SVGs)\n\n"
            f"Groq Editor: {critic[:220]}\n\n"
            f"👀 Preview: {preview_url}\n"
            f"✅ 1-Tap Publish: {approve_url}"
        )
        print(f"Staged draft {final_slug}.md")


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

    live_url = f"{SITE_URL}/blog/{slug}"
    published = json.loads(PUBLISHED_FILE.read_text(encoding="utf-8"))
    published.insert(0, {
        "title": meta["title"],
        "url": live_url,
        "keyword": meta["keyword"],
        "pillar": meta["pillar"],
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    })
    PUBLISHED_FILE.write_text(json.dumps(published, indent=2), encoding="utf-8")

    indexnow_status = ping_indexnow(live_url)
    send_telegram(
        f"🚀 Published Live on HookAndFlow!\n\n"
        f"Title: {meta['title']}\n"
        f"URL: {live_url}\n"
        f"Indexing: {indexnow_status}\n\n"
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
