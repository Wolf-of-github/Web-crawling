# HW2 — Web-crawling (USAToday)

Summary
-------
This repository contains a Python-based crawler implementation for the HW2 assignment (crawl a news site, collect statistics, and write crawl outputs). The provided spider targets USAToday and produces CSVs and a crawl report.

What’s included
----------------
- `usatoday_spider.py`: the Scrapy `CrawlSpider` implementation (main crawler logic).
- `run_usatoday_crawler.py`: simple runner script to start the spider.
- `usatoday_fetches.csv`: fetched URLs and HTTP status codes.
- `usatoday_visits.csv`: visit records (URL, size, outlinks, content-type).
- `usatoday_urls.csv`: collected outgoing URLs and inside/outside indicator.
- `usatoday_crawl_report.txt`: human-readable summary of crawl statistics.

Quick requirements
------------------
- Python 3.8+ (or your system Python)
- `scrapy` (install with pip)

Install
-------
Create a virtualenv and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install scrapy
```

Run the crawler
---------------
Start the USAToday spider with:

```bash
python run_usatoday_crawler.py
```

Outputs
-------
- CSV files are written to the repository root as they are produced. Note: `usatoday_urls.csv` may be very large.
- Final crawl report is written to `usatoday_crawl_report.txt`.

Notes and tips
--------------
- The spider uses conservative defaults in `custom_settings` (depth limit, download delay, concurrent requests). Adjust only if you understand the load implications.
- If you want to resume or re-run the crawl, back up the existing CSVs first.
- Alternatives: if you prefer Java, see `crawler4j`; for Node/JS use `crawlee`.

Submission
----------
Submit your crawler source file(s) (the spider and any runner) and the crawl statistics files (`usatoday_fetches.csv`, `usatoday_visits.csv`, `usatoday_crawl_report.txt`). If you used any LLMs to help generate code, note that in a comment inside your submitted source.

Contact / Help
--------------
Post questions on the HW2 Piazza or reach out to the course TAs.
