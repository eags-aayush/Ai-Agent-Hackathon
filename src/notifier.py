import os, requests

def post_to_slack(title, summary, url):
    webhook = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook: return
    payload = {"text": f"*{title}*\n{summary}\n<{url}|Read more>"}
    try:
        requests.post(webhook, json=payload, timeout=5)
    except:
        pass
