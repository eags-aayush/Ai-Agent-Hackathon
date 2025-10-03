import hashlib
from bs4 import BeautifulSoup

def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def clean_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for s in soup(["script","style","header","footer","nav","aside"]):
        s.decompose()
    txt = soup.get_text(separator="\n")
    return "\n".join([line.strip() for line in txt.splitlines() if line.strip()])
