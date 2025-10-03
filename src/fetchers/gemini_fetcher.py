import os
import requests

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def search_gemini(query, num=5):
    url = "https://api.gemini.com/v1/search"  # adjust endpoint if needed
    headers = {"Authorization": f"Bearer {GEMINI_API_KEY}"}
    params = {"q": query, "num": num}
    try:
        resp = requests.get(url, headers=headers, params=params, timeout=10)
        return resp.json().get("results", [])
    except:
        return []
