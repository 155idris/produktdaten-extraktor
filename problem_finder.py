import requests
import time

KEYWORDS = [
    "automate",
    "manually",
    "tedious",
    "no tool for",
    "wish there was",
    "takes too long",
    "painful process",
    "still doing manually"
]

HEADERS = {"User-Agent": "ProblemFinder/1.0"}

def search_hackernews(keyword):
    url = "https://hn.algolia.com/api/v1/search"
    params = {
        "query": keyword,
        "tags": "ask_hn",
        "hitsPerPage": 10
    }
    try:
        r = requests.get(url, headers=HEADERS, params=params, timeout=10)
        data = r.json()
        results = []
        for hit in data.get("hits", []):
            results.append({
                "titel": hit.get("title", ""),
                "punkte": hit.get("points", 0),
                "kommentare": hit.get("num_comments", 0),
                "link": f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
            })
        return results
    except Exception as e:
        print(f"Fehler: {e}")
        return []

def find_problems():
    alle_probleme = []
    for keyword in KEYWORDS:
        print(f"Suche nach: '{keyword}'...")
        ergebnisse = search_hackernews(keyword)
        alle_probleme.extend(ergebnisse)
        time.sleep(1)

    alle_probleme.sort(key=lambda x: x["kommentare"], reverse=True)

    print("\n===== TOP PROBLEME =====\n")
    for i, p in enumerate(alle_probleme[:20], 1):
        print(f"{i}. [{p['punkte']} Punkte | {p['kommentare']} Kommentare]")
        print(f"   {p['titel']}")
        print(f"   {p['link']}\n")

if __name__ == "__main__":
    find_problems()