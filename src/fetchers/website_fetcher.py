import requests
from newspaper import Article
from ..utils import clean_html
import os

HEADERS = {"User-Agent": os.getenv("USER_AGENT", "CITracker/1.0")}

def extract_article(url):
    try:
        art = Article(url)
        art.download()
        art.parse()
        return {"title": art.title, "text": art.text or clean_html(art.html)}
    except:
        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            return {"title": None, "text": clean_html(r.text)}
        except:
            return {"title": None, "text": ""}
