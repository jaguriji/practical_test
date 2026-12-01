"""Quotes Collector with Pagination (CSU1162, P5-Q06)
Needs: pip install requests beautifulsoup4 matplotlib
"""
import json
from urllib.parse import urljoin

import matplotlib.pyplot as plt
import requests
from bs4 import BeautifulSoup

BASE_URL = "http://quotes.toscrape.com"
MAX_PAGES = 3

# Used only if the website cannot be reached (data given in the question paper)
FALLBACK_HTML = """
<div class="quote"><span class="text">"The world as we have created it is a process of our thinking."</span>
 <small class="author">Albert Einstein</small>
 <div class="tags"><a class="tag">change</a><a class="tag">thinking</a></div></div>
<div class="quote"><span class="text">"It is our choices that show what we truly are."</span>
 <small class="author">J.K. Rowling</small>
 <div class="tags"><a class="tag">choices</a></div></div>
<div class="quote"><span class="text">"Try not to become a man of success."</span>
 <small class="author">Albert Einstein</small>
 <div class="tags"><a class="tag">success</a><a class="tag">thinking</a></div></div>
"""


def parse_quotes(soup):
    """Return the quotes on one page as a list of dicts."""
    quotes = []
    for block in soup.select("div.quote"):
        quotes.append({
            "text": block.select_one("span.text").get_text(strip=True),
            "author": block.select_one("small.author").get_text(strip=True),
            # A quote with no tags simply gets an empty list
            "tags": [tag.get_text(strip=True) for tag in block.select("a.tag")],
        })
    return quotes


def scrape_quotes():
    """Follow the 'Next' link for up to MAX_PAGES pages."""
    quotes = []
    url = BASE_URL
    page = 1
    try:
        while url and page <= MAX_PAGES:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            response.encoding = "utf-8"
            soup = BeautifulSoup(response.text, "html.parser")
            quotes.extend(parse_quotes(soup))
            print(f"Scraped page {page}: {url}")

            next_link = soup.select_one("li.next a")
            url = urljoin(url, next_link["href"]) if next_link else None
            page += 1
    except requests.exceptions.RequestException as error:
        print(f"Network error: {error}")
        print("Using the FALLBACK data from the question paper.")
        quotes = parse_quotes(BeautifulSoup(FALLBACK_HTML, "html.parser"))
    return quotes


def analyse(quotes):
    """Build the set of authors, tag frequencies and quotes per author."""
    authors = set()
    tag_counts = {}
    author_counts = {}
    for quote in quotes:
        name = quote["author"]
        authors.add(name)
        author_counts[name] = author_counts.get(name, 0) + 1
        for tag in quote["tags"]:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    return authors, tag_counts, author_counts


def leaders(counts):
    """Return all names sharing the highest count (handles ties)."""
    if not counts:
        return "none"
    highest = max(counts.values())
    names = [name for name, count in counts.items() if count == highest]
    return f"{', '.join(names)} ({highest})"


def plot_top_tags(tag_counts):
    """Horizontal bar chart of the top 5 tags."""
    top = sorted(tag_counts.items(), key=lambda item: item[1], reverse=True)[:5]
    names = [name for name, _ in top]
    counts = [count for _, count in top]

    plt.figure(figsize=(8, 5))
    plt.barh(names, counts)
    plt.gca().invert_yaxis()  # largest bar on top
    plt.title("Top 5 Tags")
    plt.xlabel("Number of quotes")
    plt.ylabel("Tag")
    plt.tight_layout()
    plt.savefig("top_tags.png")
    plt.show()


def main():
    quotes = scrape_quotes()

    with open("quotes.json", "w", encoding="utf-8") as file:
        json.dump(quotes, file, indent=4, ensure_ascii=False)

    authors, tag_counts, author_counts = analyse(quotes)

    print("\n----- RESULTS -----")
    print("Total quotes       :", len(quotes))
    print("Unique authors     :", len(authors))
    print("Most frequent tag  :", leaders(tag_counts))
    print("Author with most   :", leaders(author_counts))
    print("Saved: quotes.json, top_tags.png")

    plot_top_tags(tag_counts)


if __name__ == "__main__":
    main()
