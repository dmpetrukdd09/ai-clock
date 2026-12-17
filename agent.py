"""News agent: reads RSS feeds, stores new headlines, rebuilds public/index.html."""
import html, json, pathlib, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

ROOT = pathlib.Path(__file__).parent
DATA = ROOT / "news.json"
FEEDS = {
    "OpenAI": "https://openai.com/news/rss.xml",
    "Google AI": "https://blog.google/innovation-and-ai/technology/ai/rss/",
    "MIT News": "https://news.mit.edu/rss/topic/artificial-intelligence2",
    "MIT Technology Review": "https://www.technologyreview.com/topic/artificial-intelligence/feed",
    "TechCrunch": "https://techcrunch.com/category/artificial-intelligence/feed/",
    "Ars Technica": "https://arstechnica.com/ai/feed/",
    "The Decoder": "https://the-decoder.com/feed/",
    "Hugging Face": "https://huggingface.co/blog/feed.xml",
    "NVIDIA": "https://blogs.nvidia.com/feed/",
}
PER_FEED, KEEP = 8, 200
SITE = "https://ai-clock.dmpetruk-dd.workers.dev"  # replace with your own domain later
TRUSTED = {"OpenAI", "Anthropic", "Google DeepMind", "UK AI Security Institute"}
KEYWORDS = [
    "agi", "superintelligence", "frontier", "safety", "alignment", "misalignment", "risk", "regulat",
    "law", "bill", "policy", "ban", "lawsuit", "benchmark", "reasoning", "agent", "autonomous",
    "gpt", "claude", "gemini", "llama", "grok", "mistral", "deepseek", "kimi", "qwen", "mythos",
    "model", "openai", "anthropic", "deepmind", "xai", "open-weight", "open source",
    "training", "compute", "data center", "chip", "jobs", "deepfake", "security", "cyber", "robot",
]


def relevant(item):
    if item["source"] in TRUSTED:
        return True
    text = item["title"].lower()
    return any(k in text for k in KEYWORDS)


def parse(xml_bytes, source):
    items = []
    for node in ET.fromstring(xml_bytes).iter("item"):
        title = (node.findtext("title") or "").strip()
        url = (node.findtext("link") or "").strip()
        try:
            date = parsedate_to_datetime(node.findtext("pubDate"))
        except (TypeError, ValueError):
            continue
        if date.tzinfo is None:
            date = date.replace(tzinfo=timezone.utc)
        if title and url.startswith("https://") and date <= datetime.now(timezone.utc):
            items.append({"date": date.date().isoformat(), "source": source,
                          "title": title, "url": url, "summary": ""})
    return sorted(items, key=lambda i: i["date"], reverse=True)[:PER_FEED]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Accept": "application/rss+xml, application/xml, text/xml, */*"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def build(news):
    cards = []
    for n in news[:40]:
        e = {k: html.escape(v) for k, v in n.items()}
        summary = f"<p>{e['summary']}</p>" if e["summary"] else ""
        cards.append(f'<li><small>{e["date"]} · {e["source"]}</small>'
                     f'<h3><a href="{e["url"]}" rel="noopener">{e["title"]}</a></h3>{summary}</li>')
    (ROOT / "public").mkdir(exist_ok=True)
    today = datetime.now(timezone.utc).date().isoformat()
    page = (ROOT / "template.html").read_text(encoding="utf-8")
    page = page.replace("{{NEWS}}", "\n".join(cards)).replace("{{SITE}}", SITE).replace("{{TODAY}}", today)
    (ROOT / "public/index.html").write_text(page, encoding="utf-8")
    pages = [("/", today, "daily", "1.0"), ("/about.html", None, "yearly", "0.3"), ("/privacy.html", None, "yearly", "0.2")]
    urls = "".join(
        f"<url><loc>{SITE}{path}</loc>" + (f"<lastmod>{mod}</lastmod>" if mod else "") +
        f"<changefreq>{freq}</changefreq><priority>{prio}</priority></url>\n" for path, mod, freq, prio in pages)
    (ROOT / "public/sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n",
        encoding="utf-8")
    (ROOT / "public/robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")


def main():
    news = json.loads(DATA.read_text(encoding="utf-8"))
    known = {n["url"] for n in news}
    ok = 0
    for source, url in FEEDS.items():
        try:
            items = parse(fetch(url), source)
            added = 0
            for item in items:
                if item["url"] not in known:
                    news.append(item)
                    known.add(item["url"])
                    added += 1
            print(f"{source}: OK, {len(items)} found, {added} new")
            ok += 1
        except Exception as err:  # one broken feed must not stop the others
            print(f"{source}: FAILED - {type(err).__name__}: {err}")
    news = [n for n in news if relevant(n)]  # also cleans off-topic items saved earlier
    news = sorted(news, key=lambda n: n["date"], reverse=True)[:KEEP]
    DATA.write_text(json.dumps(news, ensure_ascii=False, indent=1), encoding="utf-8")
    build(news)
    if not ok:
        raise SystemExit("All feeds failed - see the lines above for the reason")


if __name__ == "__main__":
    main()
