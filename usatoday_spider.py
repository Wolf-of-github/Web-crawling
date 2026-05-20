import scrapy
from scrapy.linkextractors import LinkExtractor
from scrapy.spiders import CrawlSpider, Rule
import csv

class UsatodaySpider(CrawlSpider):
    name = 'usatoday'
    allowed_domains = ['usatoday.com']
    start_urls = [
        'https://www.usatoday.com'
    ]

    handle_httpstatus_list = [400, 403, 404, 500, 502, 503]

    custom_settings = {
        'DEPTH_LIMIT': 16,
        'CONCURRENT_REQUESTS': 16,
        'DOWNLOAD_DELAY': 0.5,
        'USER_AGENT': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36',
        'CLOSESPIDER_PAGECOUNT': 20000,
    }

    rules = (
        Rule(LinkExtractor(allow=r'.*usatoday\.com.*'), callback='parse_item', follow=True),
    )

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url=url, callback=self.parse_item, errback=self.errback)

    def errback(self, failure):
        request = failure.request
        self.stats['fetch_attempted'] += 1
        self.stats['fetch_failed'] += 1

        error_code = 404
        if hasattr(failure.value, 'response') and failure.value.response:
            error_code = failure.value.response.status

        self.fetch_writer.writerow([request.url, error_code])

        status_code = str(error_code)
        self.stats['status_codes'][status_code] = self.stats['status_codes'].get(status_code, 0) + 1

    def __init__(self, *args, **kwargs):
        super(UsatodaySpider, self).__init__(*args, **kwargs)
        # Initialize CSV files (renamed to clearer filenames)
        self.fetch_file = open('usatoday_fetches.csv', 'w', newline='')
        self.fetch_writer = csv.writer(self.fetch_file)
        self.fetch_writer.writerow(['URL', 'Status Code'])

        self.visit_file = open('usatoday_visits.csv', 'w', newline='')
        self.visit_writer = csv.writer(self.visit_file)
        self.visit_writer.writerow(['URL', 'Size (Bytes)', 'Outlinks', 'Content-Type'])

        self.urls_file = open('usatoday_urls.csv', 'w', newline='')
        self.urls_writer = csv.writer(self.urls_file)
        self.urls_writer.writerow(['URL', 'Resides In Website'])

        self.stats = {
            'fetch_attempted': 0,
            'fetch_succeeded': 0,
            'fetch_failed': 0,
            'total_urls': 0,
            'unique_urls': set(),
            'unique_internal_urls': set(),
            'unique_external_urls': set(),
            'status_codes': {},
            'file_sizes': {'<1KB': 0, '1KB~<10KB': 0, '10KB~<100KB': 0, '100KB~<1MB': 0, '>=1MB': 0},
            'content_types': {},
        }

    def parse_item(self, response):
        # Fetch statistics
        self.stats['fetch_attempted'] += 1
        print(f"URL: {response.url}, Status Code: {response.status}")

        self.fetch_writer.writerow([response.url, response.status])

        status_code = str(response.status)
        self.stats['status_codes'][status_code] = self.stats['status_codes'].get(status_code, 0) + 1

        if 200 <= response.status < 300:
            self.stats['fetch_succeeded'] += 1

            size = len(response.body)
            outlinks = len(response.css('a::attr(href)').getall())
            content_type = response.headers.get('Content-Type', b'').decode('utf-8').split(';')[0]
            self.visit_writer.writerow([response.url, size, outlinks, content_type])

            if size < 1024:
                self.stats['file_sizes']['<1KB'] += 1
            elif 1024 <= size < 10240:
                self.stats['file_sizes']['1KB~<10KB'] += 1
            elif 10240 <= size < 102400:
                self.stats['file_sizes']['10KB~<100KB'] += 1
            elif 102400 <= size < 1048576:
                self.stats['file_sizes']['100KB~<1MB'] += 1
            else:
                self.stats['file_sizes']['>=1MB'] += 1

            self.stats['content_types'][content_type] = self.stats['content_types'].get(content_type, 0) + 1
        else:
            self.stats['fetch_failed'] += 1

        for link in response.css('a::attr(href)').getall():
            absolute_url = response.urljoin(link)
            self.stats['total_urls'] += 1
            self.stats['unique_urls'].add(absolute_url)

            if 'usatoday.com' in absolute_url:
                self.stats['unique_internal_urls'].add(absolute_url)
                self.urls_writer.writerow([absolute_url, 'OK'])
                yield scrapy.Request(url=absolute_url, callback=self.parse_item, errback=self.errback)
            else:
                self.stats['unique_external_urls'].add(absolute_url)
                self.urls_writer.writerow([absolute_url, 'N_OK'])

        if self.stats['fetch_attempted'] % 10 == 0:
            self.generate_report()
            self.flush_csv_files()

    def flush_csv_files(self):
        self.fetch_file.flush()
        self.visit_file.flush()
        self.urls_file.flush()

    def closed(self, reason):
        self.generate_report()
        self.fetch_file.close()
        self.visit_file.close()
        self.urls_file.close()

    def generate_report(self):
        with open('usatoday_crawl_report.txt', 'w') as report_file:
            report_file.write(f"Name: Ishaan Apte\n")
            report_file.write(f"USC ID: 8428146401\n")
            report_file.write(f"News site crawled: usatoday.com\n")
            report_file.write(f"Number of threads: 16\n\n")

            report_file.write("Fetch Statistics\n================\n")
            report_file.write(f"# fetches attempted: {self.stats['fetch_attempted']}\n")
            report_file.write(f"# fetches succeeded: {self.stats['fetch_succeeded']}\n")
            report_file.write(f"# fetches failed or aborted: {self.stats['fetch_failed']}\n\n")

            report_file.write("Outgoing URLs\n==============\n")
            report_file.write(f"Total URLs extracted: {self.stats['total_urls']}\n")
            report_file.write(f"# unique URLs extracted: {len(self.stats['unique_urls'])}\n")
            report_file.write(f"# unique URLs within News Site: {len(self.stats['unique_internal_urls'])}\n")
            report_file.write(f"# unique URLs outside News Site: {len(self.stats['unique_external_urls'])}\n\n")

            report_file.write("Status Codes\n============\n")
            for code, count in self.stats['status_codes'].items():
                report_file.write(f"{code}: {count}\n")

            report_file.write("\nFile Sizes\n==========\n")
            for size_range, count in self.stats['file_sizes'].items():
                report_file.write(f"{size_range}: {count}\n")

            report_file.write("\nContent Types\n=============\n")
            for content_type, count in self.stats['content_types'].items():
                report_file.write(f"{content_type}: {count}\n")
