import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

def fetch_html(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36"
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")

def extract_title(soup):
    title = soup.find("h1", id="firstHeading")
    return title.get_text(strip=True) if title else "Titre introuvable"

def extract_sections_and_text(soup):
    content = soup.find("div", id="bodyContent")
    if not content:
        return {}

    data = {}
    current_title = "Introduction"
    data[current_title] = []

    for element in content.find_all(["h2", "p"]):
        if element.name == "h2":
            span = element.find("span", class_="mw-headline")
            if span:
                current_title = span.get_text(strip=True)
                data[current_title] = []
        
        elif element.name == "p":
            text = element.get_text(strip=True)
            if text:
                data[current_title].append(text)

    return data

def extract_internal_links(soup, base_url="https://fr.wikipedia.org"):
    links = []
    for link in soup.find_all("a", href=True):
        href = link["href"]
        if href.startswith("/wiki/") and ":" not in href:
            links.append(urljoin(base_url, href))
    return list(set(links))

def scrape_wikipedia(url):
    soup = fetch_html(url)
    return {
        "url": url,
        "title": extract_title(soup),
        "sections": extract_sections_and_text(soup),
        "internal_links": extract_internal_links(soup)
    }

if __name__ == "__main__":
    test_url = "https://fr.wikipedia.org/wiki/Python_(langage)"
    result = scrape_wikipedia(test_url)

    print("\n=== Titre ===")
    print(result["title"])

    print("\n=== Sections ===")
    for s, p in result["sections"].items():
        print(f"\n{s}")
        for p_ in p:
            print(" -", p_)

    print("\n=== Liens internes ===")
    for l in result["internal_links"][:20]:
        print(l)

