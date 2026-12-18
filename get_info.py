import csv
import urllib.request
import re
from bs4 import BeautifulSoup

# utf-8-sig use panna KeyError: 'title' varaadhu
with open("output.csv", "r", encoding="utf-8-sig") as f:
    csv_rows = list(csv.DictReader(f))

print("\n--- YC Article Information Finder ---")
print("(Exit panna 'quit' nu type pannunga)\n")

while True:
    query = input("Title type pannunga (e.g., how to get startup ideas): ").strip().lower()
    if query == 'quit':
        break

    matched_row = None
    for row in csv_rows:
        if query in row.get('title', '').lower():
            matched_row = row
            break

    if not matched_row:
        print("-> Indha title unga output.csv-la illa. Vera title try pannunga.\n")
        continue

    print(f"\nFound: {matched_row['title']}")
    print(f"URL: {matched_row['url']}")
    if matched_row.get('summary'):
        print(f"Saved Summary: {matched_row['summary']}\n")

    print("Fetching full info from website...\n")
    try:
        req = urllib.request.Request(matched_row['url'], headers={'User-Agent': 'Mozilla/5.0'})
        html = urllib.request.urlopen(req, timeout=10).read()
        soup = BeautifulSoup(html, 'html.parser')

        for tag in soup(["script", "style", "nav", "header", "footer"]):
            tag.decompose()

        text = soup.get_text(separator=' ')
        clean_info = re.sub(r'\s+', ' ', text).strip()

        print("--- FULL ARTICLE INFORMATION (First 1000 characters) ---")
        print(clean_info[:1000] + "...\n")
        print("-" * 60 + "\n")
    except Exception as e:
        print(f"-> Full page fetch panna mudiyala (External site/Video), mela irukura Saved Summary paarunga.\n")
