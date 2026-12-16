"""Assemble the /blog/ pages and RSS feed from body fragments.

Each post's article body lives in content/blog/<slug>.body.html; metadata is in
POSTS below. Run from the repo root:  python scripts/build-blog.py
The generated blog/*.html and public/feed.xml are committed; edit the sources, not them.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "blog"
SITE = "https://nayeemfardin.dev"

POSTS = [
    {
        "slug": "keep-credentials-away-from-the-llm",
        "body": "keep-credentials-away-from-the-llm.body.html",
        "title": "Keep credentials away from the LLM",
        "kicker": "AI + cloud security",
        "date": "2026-12-16",
        "subtitle": "Why I would not point an AI agent at a cloud account to audit it, and the design I would build instead: a deterministic collector with the only credentials, and a model with none.",
        "description": "Why AI agents are a poor fit for read-only cloud security audits, and a safer design: a credential-holding collector, a credential-less LLM over snapshots, defences against prompt injection through cloud logs and tags, and findings that actually get fixed.",
        "og": "AI agents, read-only cloud audits and prompt injection through logs: why the credential, not the model, has to be the control, and the five-layer design I would build instead.",
        "keywords": "AI security agent, cloud security audit, prompt injection, LogJack, MCP security, read-only IAM, Prowler, Firebase security, CSPM, LLM triage, Nayeem Fardin",
        "about": ["Cloud Security", "AI Security", "Prompt Injection", "Security Automation"],
        "tags": ["AWS", "Google Cloud", "Firebase", "Prowler", "MCP", "LLMs"],
        "toc": [("market", "The products solve a different problem"), ("readonly", "Read-only flags fail. IAM holds."),
                ("injection", "Injection through cloud data"), ("design", "The design: five layers"),
                ("integrity", "The leftover risk is integrity"), ("polling", "Detection without deploying"),
                ("fixed", "What gets findings fixed"), ("build", "Build it thin"), ("conclusion", "The question dissolves")],
        "og_title": "Keep credentials<br/>away from<br/>the LLM<span>.</span>",
        "og_sub": "Read-only cloud audits, AI agents, and why the credential is the control.",
    },
    {
        "slug": "gcp-viewer-reads-function-source",
        "body": "gcp-viewer-reads-function-source.body.html",
        "title": "GCP's Viewer role can download your Cloud Functions' source",
        "kicker": "Google Cloud IAM",
        "date": "2026-12-16",
        "subtitle": "The docs say basic Viewer cannot see function source code. The role definition says it can, and so did a Viewer-only account. Why that matters, and how to check your own projects.",
        "description": "Google Cloud's basic Viewer role includes cloudfunctions.functions.sourceCodeGet, despite documentation saying Viewer cannot view function source. Why that turns secrets in function code into a privilege escalation, and gcloud commands to check your projects.",
        "og": "Docs say basic Viewer can't see Cloud Functions source. roles/viewer includes sourceCodeGet, and a Viewer-only account downloaded it. Here's why that matters and how to check.",
        "keywords": "GCP Viewer role, roles/viewer, cloudfunctions.functions.sourceCodeGet, Cloud Functions source code, GCP IAM, privilege escalation, service account keys, Google Cloud security, Nayeem Fardin",
        "about": ["Google Cloud IAM", "Cloud Security", "Privilege Escalation"],
        "tags": ["Google Cloud", "IAM", "Cloud Functions", "gcloud"],
        "toc": [("docs", "What the docs say"), ("role", "What the role says"), ("why", "Why it matters"),
                ("check", "Check your own projects"), ("fix", "What to do about it")],
        "og_title": "Viewer can read<br/>your function<br/>source<span>.</span>",
        "og_sub": "The docs say Viewer can't see function source. The role says otherwise.",
    },
]

ICONS = '''        <button type="button" class="icon-btn theme-toggle" id="themeToggle" aria-label="Toggle dark mode">
          <svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"
            stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"></path>
          </svg>
          <svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"
            stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="12" cy="12" r="4.5"></circle>
            <path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"></path>
          </svg>
        </button>
        <button type="button" class="icon-btn menu-toggle" id="menuToggle" aria-label="Open menu"
          aria-expanded="false" aria-controls="siteMenu">
          <svg class="icon-menu" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"
            stroke-linecap="square" aria-hidden="true">
            <path d="M3 6h18M3 12h18M3 18h18"></path>
          </svg>
          <svg class="icon-close" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"
            stroke-linecap="square" aria-hidden="true">
            <path d="M5 5l14 14M19 5L5 19"></path>
          </svg>
        </button>'''

FONTS = '''  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link
    href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap"
    rel="stylesheet" />

  <link rel="icon" href="/favicon.ico" sizes="48x48" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <link rel="icon" href="/favicon-96x96.png" sizes="96x96" type="image/png" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
  <link rel="alternate" type="application/rss+xml" title="Nayeem Fardin: blog" href="/feed.xml" />
  <link rel="stylesheet" href="/style.css" />
  <link rel="stylesheet" href="/project-styles.css" />

  <script defer src="/_vercel/insights/script.js"></script>
  <script defer src="/_vercel/speed-insights/script.js"></script>'''


def esc(s):
    return html.escape(s, quote=True)


def iso(d):
    """Full ISO 8601 datetime: Google rejects date-only values in some rich results."""
    return f"{d}T09:00:00+06:00"


def human_date(d):
    y, m, day = d.split("-")
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
              "October", "November", "December"]
    return f"{int(day)} {months[int(m) - 1]} {y}"


def head(title, desc, url, og_desc, image, keywords, og_type, ld, extra_meta=""):
    return f'''<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)} | Nayeem Fardin</title>
  <meta name="description"
    content="{esc(desc)}" />
  <meta name="author" content="Nayeem Fardin" />
  <meta name="keywords"
    content="{esc(keywords)}" />
  <link rel="canonical" href="{url}" />
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1" />
  <meta name="theme-color" content="#E9ECEF" media="(prefers-color-scheme: light)" />
  <meta name="theme-color" content="#101215" media="(prefers-color-scheme: dark)" />
  <script type="application/ld+json">
{json.dumps(ld, indent=2, ensure_ascii=False)}
  </script>

  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description"
    content="{esc(og_desc)}" />
  <meta property="og:type" content="{og_type}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{image}" />
  <meta property="og:image:width" content="2400" />
  <meta property="og:image:height" content="1260" />
  <meta property="og:image:alt" content="{esc(title)}" />
  <meta property="og:site_name" content="Nayeem Fardin" />
  <meta property="og:locale" content="en_US" />
{extra_meta}  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description"
    content="{esc(og_desc)}" />
  <meta name="twitter:image" content="{image}" />

  <script src="/head.js"></script>
{FONTS}
</head>

<body>
  <a class="skip-link" href="#main">Skip to content</a>

  <header class="site-header" id="siteHeader">
    <nav class="site-nav" aria-label="Primary">
      <a href="/" class="brand" aria-label="Nayeem Fardin, home">
        <span class="brand__mark" aria-hidden="true">NF</span>
        <span class="brand__name">nayeem.fardin</span>
      </a>
      <div class="site-nav__menu" id="siteMenu">
        <ul class="site-nav__links">
          <li><a class="navlink" href="/">← home</a></li>
          <li><a class="navlink" href="/blog/">blog</a></li>
          <li><a class="navlink" href="/platform-security.html">security</a></li>
          <li><a class="navlink" href="/#work">work</a></li>
          <li><a class="navlink" href="/#contact">contact</a></li>
        </ul>
        <a class="btn header-cta" href="/resume.pdf" target="_blank" rel="noopener">Resume ↗</a>
      </div>
      <div class="site-nav__actions">
{ICONS}
      </div>
    </nav>
  </header>
'''


TAIL = '''
  <footer class="site-footer">
    <div class="site-footer__inner">
      <p>&copy; 2026 Nayeem Fardin · <a href="/feed.xml">rss</a></p>
      <p>built with biriyani &amp; caffeine · uptime: so far so good</p>
    </div>
  </footer>

  <button type="button" id="backToTopBtn" class="icon-btn back-to-top" aria-label="Back to top">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="square"
      aria-hidden="true">
      <path d="M12 19V5M5 12l7-7 7 7"></path>
    </svg>
  </button>

  <script type="module" src="/main.js"></script>
</body>

</html>
'''


def words(fragment):
    text = re.sub(r"<[^>]+>", " ", fragment)
    return len(text.split())


def post_page(p, other):
    url = f"{SITE}/blog/{p['slug']}.html"
    image = f"{SITE}/og/{p['slug']}.png"
    body = (SRC / p["body"]).read_text(encoding="utf-8")
    minutes = max(1, round(words(body) / 230))
    p["minutes"] = minutes
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BlogPosting",
                "@id": f"{url}#article",
                "headline": p["title"],
                "description": p["description"],
                "url": url,
                "mainEntityOfPage": url,
                "image": image,
                "author": {"@id": f"{SITE}/#person", "@type": "Person", "name": "Nayeem Fardin", "url": f"{SITE}/"},
                "publisher": {"@id": f"{SITE}/#person"},
                "datePublished": iso(p["date"]),
                "dateModified": iso(p["date"]),
                "wordCount": words(body),
                "inLanguage": "en",
                "isPartOf": {"@id": f"{SITE}/blog/#blog"},
                "about": p["about"],
                "keywords": p["tags"],
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog/"},
                    {"@type": "ListItem", "position": 3, "name": p["title"]},
                ],
            },
        ],
    }
    extra = (f'  <meta property="article:published_time" content="{iso(p["date"])}" />\n'
             f'  <meta property="article:author" content="Nayeem Fardin" />\n')
    toc = "\n".join(f'              <li><a href="#{a}">{esc(t)}</a></li>' for a, t in p["toc"])
    tags = "\n".join(f'              <span class="tech-tag">{esc(t)}</span>' for t in p["tags"])
    out = head(p["title"], p["description"], url, p["og"], image, p["keywords"], "article", ld, extra)
    out += f'''
  <main class="project-showcase post" id="main">
    <div class="container">

      <a href="/blog/" class="brutalist-back-btn"><span aria-hidden="true">←</span> all posts</a>

      <header class="project-showcase__header">
        <p class="case-eyebrow"><span>blog / {esc(p["kicker"])} / <time datetime="{p["date"]}">{human_date(p["date"])}</time> / {minutes} min read</span></p>
        <h1 class="project-showcase__title post__title">{esc(p["title"])}</h1>
        <p class="project-showcase__subtitle">{esc(p["subtitle"])}</p>
      </header>

      <div class="project-showcase__content">
        <article class="project-showcase__body">

{body.rstrip()}

        </article>

        <aside class="project-sidebar">
          <div class="project-sidebar__section">
            <div class="project-sidebar__heading">Published</div>
            <p class="project-sidebar__value"><time datetime="{p["date"]}">{human_date(p["date"])}</time> · {minutes} min read</p>
          </div>
          <div class="project-sidebar__section">
            <div class="project-sidebar__heading">On this page</div>
            <ul>
{toc}
            </ul>
          </div>
          <div class="project-sidebar__section">
            <div class="project-sidebar__heading">Topics</div>
            <div class="skill-group__badges">
{tags}
            </div>
          </div>
          <div class="project-sidebar__section">
            <div class="project-sidebar__heading">Related</div>
            <ul>
              <li><a href="/blog/{other["slug"]}.html">{esc(other["title"])}</a></li>
              <li><a href="/platform-security.html">Platform &amp; security work</a></li>
            </ul>
          </div>
        </aside>
      </div>
    </div>
  </main>

  <nav class="case-next" aria-label="More">
    <a href="/blog/">
      <span class="case-next__kicker">← ALL POSTS</span>
      <span class="case-next__title">Blog</span>
    </a>
    <a href="/blog/{other["slug"]}.html" class="case-next__fwd">
      <span class="case-next__kicker">NEXT POST →</span>
      <span class="case-next__title">{esc(other["title"])}</span>
    </a>
  </nav>
'''
    out += TAIL
    return out


def index_page(posts):
    url = f"{SITE}/blog/"
    desc = ("The blog of Nayeem Fardin on platform engineering and cloud security: AWS and Google Cloud IAM, "
            "security audits, incident response, and using AI safely around production infrastructure.")
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Blog",
                "@id": f"{url}#blog",
                "name": "Nayeem Fardin: blog",
                "description": desc,
                "url": url,
                "inLanguage": "en",
                "author": {"@id": f"{SITE}/#person", "@type": "Person", "name": "Nayeem Fardin", "url": f"{SITE}/"},
                "isPartOf": {"@id": f"{SITE}/#website"},
                "blogPost": [{"@id": f"{SITE}/blog/{p['slug']}.html#article"} for p in posts],
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Blog"},
                ],
            },
        ],
    }
    out = head("Blog", desc, url, "Notes on platform engineering and cloud security: IAM, audits, incidents, and AI around production infrastructure.",
               f"{SITE}/og-image.png", "cloud security blog, platform engineering, GCP IAM, AWS security, AI security, Nayeem Fardin",
               "website", ld)
    cards = []
    for i, p in enumerate(posts):
        color = "lime" if i % 2 == 0 else "orange"
        mod = "" if color == "lime" else " work-card--orange"
        cards.append(f'''        <article class="box work-card{mod} post-card reveal">
          <div class="work-card__bar bg-{color}"><span>{esc(p["kicker"]).upper()}</span><span><time datetime="{p["date"]}">{human_date(p["date"])}</time></span></div>
          <div class="work-card__body">
            <h2 class="post-card__title"><a href="/blog/{p["slug"]}.html">{esc(p["title"])}</a></h2>
            <p>{esc(p["subtitle"])}</p>
            <p class="work-card__stack">{" · ".join(esc(t) for t in p["tags"])} · {p["minutes"]} min read</p>
            <div class="work-card__actions">
              <a class="btn btn--sm btn--strong" href="/blog/{p["slug"]}.html">Read it →<span
                  class="visually-hidden">: {esc(p["title"])}</span></a>
            </div>
          </div>
        </article>''')
    cards = "\n\n".join(cards)
    out += f'''
  <main id="main">
    <section class="wrap section blog" aria-labelledby="blog-h">
      <div class="section-head">
        <div class="section-head__title">
          <span class="section-num">//</span>
          <h1 id="blog-h">Blog.</h1>
        </div>
        <span class="section-head__aside"><a class="tlink" href="/feed.xml">rss feed</a></span>
      </div>
      <p class="section-intro__text">Longer notes on platform engineering and cloud security: what I found, how I
        checked it, and what I would do about it. Client work stays anonymised; anything still unfixed stays
        out.</p>

      <div class="work-grid">

{cards}

      </div>
    </section>
  </main>
'''
    out += TAIL
    return out


def feed(posts):
    items = []
    for p in posts:
        y, m, d = map(int, p["date"].split("-"))
        import datetime
        dt = datetime.datetime(y, m, d, 9, 0, tzinfo=datetime.timezone.utc)
        pub = dt.strftime("%a, %d %b %Y %H:%M:%S +0000")
        link = f"{SITE}/blog/{p['slug']}.html"
        items.append(f'''    <item>
      <title>{html.escape(p["title"])}</title>
      <link>{link}</link>
      <guid isPermaLink="true">{link}</guid>
      <pubDate>{pub}</pubDate>
      <description>{html.escape(p["description"])}</description>
    </item>''')
    newest = max(p["date"] for p in posts)
    import datetime
    y, m, d = map(int, newest.split("-"))
    build = datetime.datetime(y, m, d, 9, 0, tzinfo=datetime.timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Nayeem Fardin: blog</title>
    <link>{SITE}/blog/</link>
    <atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml" />
    <description>Notes on platform engineering and cloud security.</description>
    <language>en</language>
    <lastBuildDate>{build}</lastBuildDate>
{chr(10).join(items)}
  </channel>
</rss>
'''


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print("wrote", path.relative_to(ROOT))


for i, p in enumerate(POSTS):
    write(ROOT / "blog" / f"{p['slug']}.html", post_page(p, POSTS[1 - i]))
write(ROOT / "blog" / "index.html", index_page(POSTS))
write(ROOT / "public" / "feed.xml", feed(POSTS))
(ROOT / "content" / "blog" / "og.json").write_text(json.dumps([{k: p[k] for k in ("slug", "kicker", "og_title", "og_sub")} for p in POSTS]),
                             encoding="utf-8")
