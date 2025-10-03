import os
from googleapiclient.discovery import build

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)

def search_query_videos(query, max_results=5):
    res = youtube.search().list(part="snippet", q=query, maxResults=max_results, order="date").execute()
    items = []
    for it in res.get("items", []):
        if it["id"].get("videoId"):
            snip = it["snippet"]
            items.append({
                "title": snip["title"],
                "url": f"https://www.youtube.com/watch?v={it['id']['videoId']}",
                "description": snip.get("description"),
                "publishedAt": snip.get("publishedAt"),
                "source_type": "youtube"
            })
    return items
