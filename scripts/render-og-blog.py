"""Render share cards for /blog/ posts into public/og/<slug>.png (2400x1260).

Reads content/blog/og.json (written by scripts/build-blog.py) and screenshots
og-note.html with headless Chrome. Run from anywhere:  python scripts/render-og-notes.py
"""
import json, subprocess, tempfile
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent.parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
out = ROOT / "public" / "og"
out.mkdir(parents=True, exist_ok=True)
template = (ROOT / "og-post.html").as_uri()

for post in json.loads((ROOT / "content" / "blog" / "og.json").read_text(encoding="utf-8")):
    q = urlencode({"k": "-".join(post["slug"].split("-")[:2]) + ".md", "t": post["og_title"], "s": post["og_sub"]})
    target = out / f"{post['slug']}.png"
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=2",
                        "--window-size=1200,630", "--virtual-time-budget=5000", f"--user-data-dir={profile}",
                        f"--screenshot={target}", f"{template}?{q}"], check=True, capture_output=True)
    print("rendered", target.relative_to(ROOT))
