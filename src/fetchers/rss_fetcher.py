import feedparser

def fetch_rss(feed_url):
    feed = feedparser.parse(feed_url)
    items = []
    for e in feed.entries:
        items.append({
            "title": e.get("title"),
            "url": e.get("link"),
            "published": e.get("published"),
            "summary": e.get("summary"),
            "source_type": "rss"
        })
    return items
