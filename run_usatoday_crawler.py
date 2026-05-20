from scrapy.crawler import CrawlerProcess
from usatoday_spider import UsatodaySpider

if __name__ == '__main__':
    process = CrawlerProcess()
    process.crawl(UsatodaySpider)
    process.start()
