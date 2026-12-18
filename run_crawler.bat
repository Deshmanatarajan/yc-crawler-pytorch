@echo off
cd /d "C:\Users\deshma\OneDrive\Desktop\yc_project\yu_crawler"
scrapy crawl yc_news -o output.csv
start "" "output.csv"
