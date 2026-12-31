import requests
from pathlib import Path


HEADERS = {
    "User-Agent": "FlyRankInternship-A9/1.0 (+https://github.com/inert-brain/flyrank)"
}

URL = "https://books.toscrape.com/catalogue/page-1.html"
CACHE_DIR = Path(__file__).resolve().parent.parent / "cache"
CACHE_FILE = CACHE_DIR / "catalogue-page-1.html"

def fetch_page(url: str, cache_file: Path) -> str | None:
    if cache_file.exists():
        html = cache_file.read_text(encoding="utf-8")
        print(f"CACHE HIT {cache_file.name} ({cache_file.stat().st_size} bytes)")
        return html

    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
    except requests.RequestException as e:
        print(f"FAILED {url}: {e}")
        return None

    if response.status_code != 200:
        print(f"FAILED {url}: status {response.status_code}")
        return None

    cache_file.parent.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(response.text, encoding="utf-8")
    print(f"FETCH {url} -> {cache_file.name} ({cache_file.stat().st_size} bytes)")
    return response.text


if __name__ == "__main__":
    fetch_page(URL, CACHE_FILE)
