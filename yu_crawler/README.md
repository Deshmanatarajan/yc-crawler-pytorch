# Automated Incremental Web Crawler & PyTorch NLP Pipeline

An end-to-end automated data engineering and machine learning pipeline that incrementally crawls startup news and essays from **Y Combinator**, deduplicates URLs, exports clean structured data to CSV/LibreOffice, and trains a **PyTorch** text classification model.

## Pipeline Architecture
1. **Incremental Extraction (`yu_crawler/spiders/yc_spider.py`):** Scrapes new links and extracts clean, tag-free article summaries while skipping previously crawled URLs (`seen_urls`).
2. **Structured Storage (`output.csv`):** Appends new records in `utf-8-sig` format for clean spreadsheet viewing.
3. **Daily Automation (`run_crawler.bat` + Windows Task Scheduler):** Runs automatically on a daily schedule and opens the updated dataset in LibreOffice Calc.
4. **Tensor Conversion (`load_pytorch.py`):** Cleans text, builds a dynamic vocabulary, and converts headlines into padded PyTorch tensors.
5. **Model Training & Search (`train_model.py` & `get_info.py`):** Trains a PyTorch neural network classifier (`AI / Tech` vs `Startup / Essay`) and provides an interactive CLI to fetch article summaries.

## Quick Start Commands
```bash
# Install dependencies
pip install scrapy beautifulsoup4 torch

# Run incremental crawler
scrapy crawl yc_news -o output.csv

# Load data as PyTorch Tensors
python load_pytorch.py

# Train PyTorch Classifier
python train_model.py

# Search article info interactively
python get_info.py
```
