from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from src.db import documents_col
from src.utils import text_hash
from src.fetchers import rss_fetcher, website_fetcher, gemini_fetcher
from src.ai import summarize_and_classify
from src.notifier import post_to_slack

COMPETITORS = {
    "Oppo": {
        "rss_feeds": ["https://news.google.com/rss/search?q=Oppo+launch+OR+Oppo+product&hl=en-US&gl=US&ceid=US:en"],
        "keywords": ["Oppo launch", "Oppo product"]
    },
    "Samsung": {
        "rss_feeds": ["https://news.samsung.com/global/feed"],
        "keywords": ["Samsung launch", "Samsung product"]
    },
}

MAX_ITEMS_PER_COMPETITOR = 5  # limit for demo

def process_doc(competitor, source_type, url, title, text, meta=None):
    h = text_hash(title + text)
    existing = documents_col.find_one({"url": url, "text_hash": h})
    if existing:
        print("No change:", url)
        return
    ai_result = summarize_and_classify(title, text, competitor)
    doc = {
        "competitor": competitor,
        "source_type": source_type,
        "url": url,
        "title": title,
        "raw_text": text,
        "text_hash": h,
        "summary": ai_result.get("summary"),
        "category": ai_result.get("category"),
        "priority": int(ai_result.get("priority", 5)),
        "meta": meta or {},
        "fetched_at": datetime.utcnow()
    }
    documents_col.update_one({"url": url}, {"$set": doc}, upsert=True)
    print("Processed:", url)
    if doc["priority"] >= 7:
        post_to_slack(doc["title"], doc["summary"], doc["url"])

def job():
    for comp, cfg in COMPETITORS.items():
        processed_count = 0

        # RSS
        for feed in cfg["rss_feeds"]:
            for item in rss_fetcher.fetch_rss(feed):
                if processed_count >= MAX_ITEMS_PER_COMPETITOR:
                    break
                title = item.get("title")
                url = item.get("url")
                article = website_fetcher.extract_article(url)
                process_doc(comp, "rss", url, title or article["title"], article["text"])
                processed_count += 1

        # Gemini API search
        processed_count = 0
        for kw in cfg["keywords"]:
            if processed_count >= MAX_ITEMS_PER_COMPETITOR:
                break
            results = gemini_fetcher.search_gemini(kw, num=5)
            for r in results:
                if processed_count >= MAX_ITEMS_PER_COMPETITOR:
                    break
                title = r.get("title")
                url = r.get("url")
                text = r.get("snippet", "")
                process_doc(comp, "gemini_search", url, title, text)
                processed_count += 1

        # YouTube (skipped)
        # for kw in cfg["keywords"]:
        #     for vid in youtube_fetcher.search_query_videos(kw, max_results=3):
        #         text = (vid.get("title") or "") + "\n\n" + (vid.get("description") or "")
        #         process_doc(comp, "youtube", vid.get("url"), vid.get("title"), text, meta={"publishedAt": vid.get("publishedAt")})

if __name__ == "__main__":
    sched = BlockingScheduler()
    sched.add_job(job, "interval", minutes=30)  # adjust interval for demo
    print("Scheduler started")
    job()  # run immediately
    sched.start()
