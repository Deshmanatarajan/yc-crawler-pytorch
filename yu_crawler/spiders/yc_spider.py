import scrapy
import csv
import os
import re
import html
from bs4 import BeautifulSoup

class YCSpider(scrapy.Spider):
    name = "yc_news"
    start_urls = ["https://ycombinator.com"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.seen_urls = set()
        if os.path.exists("output.csv"):
            with open("output.csv", "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row.get("url"):
                        self.seen_urls.add(row["url"])

    def clean_symbols(self, text):
        # HTML entities & curly quotes/dashes-ah normal English-ah maathurom
        text = html.unescape(text)
        replacements = {
            "\u2019": "'", "\u2018": "'",
            "\u201c": '"', "\u201d": '"',
            "\u2014": " - ", "\u2013": "-",
            "\u2026": "...", "\xa0": " "
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        text = re.sub(r'\{.*?\}|\[.*?\]|<.*?>', '', text)
        text = re.sub(r'[^a-zA-Z0-9\s.,!?\'"()$-]', ' ', text)
        return re.sub(r'\s+', ' ', text).strip()

    def parse(self, response):
        for link in response.css("a"):
            title = link.css("::text").get()
            url = link.css("::attr(href)").get()
            
            if title and len(title.strip()) > 20 and url:
                full_url = response.urljoin(url)
                clean_title = self.clean_symbols(title)
                
                if full_url not in self.seen_urls:
                    self.seen_urls.add(full_url)
                    yield response.follow(
                        full_url,
                        callback=self.parse_article,
                        meta={"title": clean_title, "url": full_url},
                        errback=self.handle_error
                    )

    def parse_article(self, response):
        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style", "nav", "header", "footer", "aside", "form", "button", "svg", "noscript"]):
            tag.decompose()
            
        meta_desc = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", attrs={"property": "og:description"})
        if meta_desc and meta_desc.get("content") and len(meta_desc["content"].strip()) > 40:
            raw_text = meta_desc["content"].strip()
        else:
            good_sentences = []
            for p in soup.find_all(["p", "article"]):
                txt = p.get_text(" ", strip=True)
                if len(txt) > 50 and "." in txt and "{" not in txt:
                    good_sentences.append(txt)
            raw_text = " ".join(good_sentences)

        clean_text = self.clean_symbols(raw_text)
        if not clean_text or len(clean_text) < 30:
            clean_text = f"Article about {response.meta['title']}. Click URL to read full story."

        yield {
            "title": response.meta["title"],
            "url": response.meta["url"],
            "summary": clean_text[:280] + ("..." if len(clean_text) > 280 else "")
        }

    def handle_error(self, failure):
        request = failure.request
        yield {
            "title": request.meta["title"],
            "url": request.meta["url"],
            "summary": f"Article about {request.meta['title']}. Open URL in browser to view."
        }
