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
        "title": "Keep cloud credentials away from the LLM",
        "seo_title": "AI cloud security audits: keep credentials away from the LLM",
        "kicker": "AI + cloud security",
        "date": "2026-12-16",
        "updated": "2026-12-17",
        "subtitle": "Should an AI agent audit your cloud account? Mostly no. The design I would build instead: deterministic code holds the only credentials, and the model works from a snapshot.",
        "description": "Prompt injection through cloud logs makes AI audit agents risky. A safer design: a collector holds the only read-only credentials and the LLM holds none.",
        "og": "Should an AI agent audit your cloud? Not with credentials. A collector holds the only read-only access, and the LLM writes the report from a snapshot.",
        "keywords": "AI cloud security audit, AI security agent, credential-less LLM, prompt injection cloud logs, LogJack, MCP security, read-only IAM, Prowler, Firebase security audit, CSPM, LLM triage, Nayeem Fardin",
        "about": ["Cloud Security", "AI Security", "Prompt Injection", "Security Automation"],
        "tags": ["AWS", "Google Cloud", "Firebase", "Prompt injection", "MCP", "LLMs"],
        "toc": [("market", "Why not buy an agent?"), ("readonly", "Is a read-only flag enough?"),
                ("injection", "Injection through cloud logs"), ("design", "The design: five layers"),
                ("integrity", "What a hijacked model can do"), ("polling", "Detection between audits"),
                ("fixed", "What gets findings fixed?"), ("build", "Build it thin"),
                ("conclusion", "Should an AI agent audit your cloud?")],
        "og_title": "Keep cloud<br/>credentials away<br/>from the LLM<span>.</span>",
        "og_sub": "AI agents and read-only cloud audits: the credential is the control.",
        "faq": [
            ["Should an AI agent audit a cloud account?",
             "Not with credentials. Deterministic code should hold the only cloud credentials and decide which findings exist. An LLM can then triage and write the report from a snapshot, with no cloud access of its own."],
            ["Can prompt injection reach an AI agent through cloud logs?",
             "Yes. In the LogJack study (arXiv 2604.15368), payloads planted in cloud logs hijacked agents holding CLI and shell tools at rates from 0.0% to 86.2% depending on the model. The sample is small, so a low rate is not immunity."],
            ["What is a credential-less LLM audit design?",
             "It is a design where deterministic code holds the only cloud credentials and the model works from a snapshot. If injected text hijacks the model, it can distort a report but cannot change the cloud."],
        ],
    },
    {
        "slug": "gcp-viewer-reads-function-source",
        "body": "gcp-viewer-reads-function-source.body.html",
        "title": "GCP's basic Viewer role can download Cloud Functions source code",
        "seo_title": "GCP Viewer role can download Cloud Functions source code",
        "kicker": "Google Cloud IAM",
        "date": "2026-12-16",
        "updated": "2026-12-17",
        "subtitle": "The docs say basic Viewer cannot see function source code. The role definition says it can, and a Viewer-only identity downloaded it. Why that matters, and how to check your own projects.",
        "description": "Google's docs say the basic Viewer role cannot view Cloud Functions source. roles/viewer includes cloudfunctions.functions.sourceCodeGet. How to check yours.",
        "og": "Google's docs say basic Viewer can't view Cloud Functions source. roles/viewer includes sourceCodeGet, and a Viewer-only identity downloaded it. How to check.",
        "keywords": "GCP Viewer role, roles/viewer, cloudfunctions.functions.sourceCodeGet, generateDownloadUrl, Cloud Functions source code, GCP IAM, basic roles, service account keys, Google Cloud security, Nayeem Fardin",
        "about": ["Google Cloud IAM", "Cloud Security", "Privilege Escalation"],
        "tags": ["Google Cloud", "IAM", "Cloud Functions", "gcloud"],
        "toc": [("docs", "Can Viewer see function source?"), ("role", "What the role definition says"),
                ("why", "Why it matters"), ("check", "How to check who can download"), ("fix", "What to do about it")],
        "og_title": "Viewer can<br/>download your<br/>function source<span>.</span>",
        "og_sub": "The docs say Viewer can't see function source. The role says otherwise.",
        "faq": [
            ["Can the GCP Viewer role see Cloud Functions source code?",
             "Yes, on 1st-gen Cloud Functions as checked on 13 December 2026. The basic Viewer role (roles/viewer) includes cloudfunctions.functions.sourceCodeGet, and a Viewer-only identity downloaded a function's source archive."],
            ["Which permission controls Cloud Functions source download?",
             "cloudfunctions.functions.sourceCodeGet. The v1 API method projects.locations.functions.generateDownloadUrl checks it and returns a short-lived signed URL for the source archive."],
            ["How do I check who can download function source in my project?",
             "Run gcloud asset analyze-iam-policy at organisation scope with --full-resource-name set to the project, --permissions=cloudfunctions.functions.sourceCodeGet and --expand-groups. It needs the Cloud Asset API enabled."],
        ],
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


AUTHOR = {
    "@type": "Person",
    "@id": f"{SITE}/#person",
    "name": "Nayeem Fardin",
    "alternateName": "NFRohan",
    "url": f"{SITE}/",
    "jobTitle": "Software Engineer, Platform & Cloud Security",
    "worksFor": {"@type": "Organization", "name": "Intelligent Machines", "url": "https://intelmachines.ai/"},
    "sameAs": ["https://github.com/NFRohan", "https://www.linkedin.com/in/nayeemfardin/"],
}
BLOG_REF = {"@type": "Blog", "@id": f"{SITE}/blog/#blog", "name": "Nayeem Fardin: blog", "url": f"{SITE}/blog/"}


def doc_title(seo):
    """<title>: append the name when it still fits in ~70 characters."""
    full = f"{seo} | Nayeem Fardin"
    return full if len(full) <= 70 else seo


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


def head(title, desc, url, og_desc, image, keywords, og_type, ld, extra_meta="", page_title=None):
    return f'''<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(page_title or title + " | Nayeem Fardin")}</title>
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
    updated = p.get("updated", p["date"])
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BlogPosting",
                "@id": f"{url}#article",
                "headline": p["title"],
                "description": p["description"],
                "url": url,
                "mainEntityOfPage": {"@type": "WebPage", "@id": url},
                "image": {"@type": "ImageObject", "url": image, "width": 2400, "height": 1260},
                "author": AUTHOR,
                "publisher": AUTHOR,
                "datePublished": iso(p["date"]),
                "dateModified": iso(updated),
                "wordCount": words(body),
                "inLanguage": "en",
                "isPartOf": BLOG_REF,
                "about": [{"@type": "Thing", "name": a} for a in p["about"]],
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
            {
                "@type": "FAQPage",
                "@id": f"{url}#faq",
                "mainEntity": [{"@type": "Question", "name": q,
                                "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p.get("faq", [])],
            },
        ],
    }
    if not p.get("faq"):
        ld["@graph"].pop()
    extra = (f'  <meta property="article:published_time" content="{iso(p["date"])}" />\n'
             f'  <meta property="article:modified_time" content="{iso(updated)}" />\n'
             f'  <meta property="article:author" content="{SITE}/" />\n'
             f'  <meta property="article:section" content="{esc(p["kicker"])}" />\n'
             + "".join(f'  <meta property="article:tag" content="{esc(t)}" />\n' for t in p["tags"]))
    faq_html = ""
    if p.get("faq"):
        items = "\n".join(f'''            <details class="faq">
              <summary><span class="faq__n">Q.{i:02d}</span>{esc(q)}</summary>
              <div class="faq__a">
                <p>{esc(a)}</p>
              </div>
            </details>''' for i, (q, a) in enumerate(p["faq"], 1))
        faq_html = f'''

          <h2 id="faq">Questions</h2>
          <div class="faq-list post-faq">
{items}
          </div>'''
    toc_items = list(p["toc"]) + ([("faq", "Questions")] if p.get("faq") else [])
    updated_html = (f' · updated <time datetime="{updated}">{human_date(updated)}</time>'
                    if updated != p["date"] else "")
    toc = "\n".join(f'              <li><a href="#{a}">{esc(t)}</a></li>' for a, t in toc_items)
    tags = "\n".join(f'              <span class="tech-tag">{esc(t)}</span>' for t in p["tags"])
    out = head(p["title"], p["description"], url, p["og"], image, p["keywords"], "article", ld, extra,
               page_title=doc_title(p.get("seo_title", p["title"])))
    out += f'''
  <main class="project-showcase post" id="main">
    <div class="container">

      <a href="/blog/" class="brutalist-back-btn"><span aria-hidden="true">←</span> all posts</a>

      <header class="project-showcase__header">
        <p class="case-eyebrow"><span>blog / {esc(p["kicker"])} / <time datetime="{p["date"]}">{human_date(p["date"])}</time> / {minutes} min read</span></p>
        <h1 class="project-showcase__title post__title">{esc(p["title"])}</h1>
        <p class="project-showcase__subtitle">{esc(p["subtitle"])}</p>
        <p class="post__byline">By <a href="/#about" rel="author">Nayeem Fardin</a>, platform and cloud security
          engineer at Intelligent Machines · <time datetime="{p["date"]}">{human_date(p["date"])}</time>{updated_html}</p>
      </header>

      <div class="project-showcase__content">
        <article class="project-showcase__body">

{body.rstrip()}{faq_html}

          <aside class="post-author" aria-label="About the author">
            <p class="post-author__name">Nayeem Fardin</p>
            <p>Software engineer at Intelligent Machines in Dhaka, working on platform engineering and cloud security
              across AWS and Google Cloud. I run read-only security audits of production cloud accounts every month;
              posts here come from that work, with client details left out. <a href="/platform-security.html">More
                on the work</a> · <a href="/#contact">contact</a></p>
          </aside>

        </article>

        <aside class="project-sidebar">
          <div class="project-sidebar__section">
            <div class="project-sidebar__heading">Published</div>
            <p class="project-sidebar__value"><time datetime="{p["date"]}">{human_date(p["date"])}</time> · {minutes} min read{updated_html}</p>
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
                "author": AUTHOR,
                "blogPost": [{"@type": "BlogPosting", "@id": f"{SITE}/blog/{p['slug']}.html#article",
                              "headline": p["title"], "url": f"{SITE}/blog/{p['slug']}.html",
                              "datePublished": iso(p["date"]), "dateModified": iso(p.get("updated", p["date"])),
                              "author": {"@id": f"{SITE}/#person", "@type": "Person", "name": "Nayeem Fardin"}}
                             for p in posts],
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
    out = head("Blog: cloud security and platform engineering", desc, url, "Notes on platform engineering and cloud security: IAM, audits, incidents, and AI around production infrastructure.",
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
        dt = datetime.datetime(y, m, d, 9, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=6)))
        pub = dt.strftime("%a, %d %b %Y %H:%M:%S +0600")
        link = f"{SITE}/blog/{p['slug']}.html"
        full = (SRC / p["body"]).read_text(encoding="utf-8").replace('href="/', f'href="{SITE}/')
        full = full.replace("]]>", "]]&gt;")
        items.append(f'''    <item>
      <title>{html.escape(p["title"])}</title>
      <link>{link}</link>
      <guid isPermaLink="true">{link}</guid>
      <pubDate>{pub}</pubDate>
      <dc:creator>Nayeem Fardin</dc:creator>
      <description>{html.escape(p["description"])}</description>
      <content:encoded><![CDATA[{full}]]></content:encoded>
    </item>''')
    newest = max(p["date"] for p in posts)
    import datetime
    y, m, d = map(int, newest.split("-"))
    build = datetime.datetime(y, m, d, 9, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=6))).strftime("%a, %d %b %Y %H:%M:%S +0600")
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:content="http://purl.org/rss/1.0/modules/content/">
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
