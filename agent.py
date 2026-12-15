"""News agent: reads RSS feeds, stores new headlines, rebuilds public/index.html."""
import html, json, pathlib, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

ROOT = pathlib.Path(__file__).parent
DATA = ROOT / "news.json"
FEEDS = {
    "OpenAI": "https://openai.com/news/rss.xml",
    "Google DeepMind": "https://deepmind.google/blog/rss.xml",
    "MIT News": "https://news.mit.edu/rss/topic/artificial-intelligence2",
    "MIT Technology Review": "https://www.technologyreview.com/topic/artificial-intelligence/feed",
    "TechCrunch": "https://techcrunch.com/category/artificial-intelligence/feed/",
}
PER_FEED, KEEP = 5, 200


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
    req = urllib.request.Request(url, headers={"User-Agent": "AIClockNewsBot/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def build(news):
    cards = []
    for n in news[:40]:
        e = {k: html.escape(v) for k, v in n.items()}
        summary = f"<p>{e['summary']}</p>" if e["summary"] else ""
        cards.append(f'<li><small>{e["date"]} · {e["source"]}</small>'
                     f'<h3><a href="{e["url"]}" rel="noopener">{e["title"]}</a></h3>{summary}</li>')
    page = (ROOT / "template.html").read_text(encoding="utf-8")
    (ROOT / "public/index.html").write_text(page.replace("{{NEWS}}", "\n".join(cards)), encoding="utf-8")


def main():
    news = json.loads(DATA.read_text(encoding="utf-8"))
    known = {n["url"] for n in news}
    ok = 0
    for source, url in FEEDS.items():
        try:
            for item in parse(fetch(url), source):
                if item["url"] not in known:
                    news.append(item)
                    known.add(item["url"])
            ok += 1
        except Exception as err:  # one broken feed must not stop the others
            print(f"{source}: {err}")
    news = sorted(news, key=lambda n: n["date"], reverse=True)[:KEEP]
    DATA.write_text(json.dumps(news, ensure_ascii=False, indent=1), encoding="utf-8")
    build(news)
    if not ok:
        raise SystemExit("All feeds failed")


if __name__ == "__main__":
    main()
