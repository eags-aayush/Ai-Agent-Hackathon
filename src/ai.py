import os
import requests

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def summarize_and_classify(title, text, competitor):
    prompt = f"""
You are a startup competitive analyst.
Given content from {competitor}:

Title: {title}
Content: {text}

Tasks:
1) Summarize in 1-2 sentences.
2) Classify into Product/Marketing/Pricing/Funding/Other.
3) Suggest 1 action item for a small startup.
4) Assign priority 1-10.

Return JSON: {{ "summary": "...", "category": "...", "action": "...", "priority": int }}
"""
    url = "https://api.gemini.com/v1/ai/summarize"  # replace with correct Gemini AI endpoint
    headers = {"Authorization": f"Bearer {GEMINI_API_KEY}"}
    data = {"prompt": prompt}

    try:
        print(f"Calling Gemini AI for: {title[:50]}...")  # debug
        resp = requests.post(url, headers=headers, json=data, timeout=10)
        resp.raise_for_status()
        result = resp.json()
        # Ensure all keys exist
        return {
            "summary": result.get("summary", title),
            "category": result.get("category", "Other"),
            "action": result.get("action", ""),
            "priority": int(result.get("priority", 5))
        }
    except Exception as e:
        print("Gemini AI call failed:", e)
        return {"summary": title, "category": "Other", "action": "", "priority": 5}
