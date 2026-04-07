import scrapy
from scrapy.crawler import CrawlerProcess


class DivanSpider(scrapy.Spider):
    name = "divan"
    allowed_domains = ["divan.ru"]
    start_urls = ["https://divan.ru/category/divany-i-kresla"]

    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'DOWNLOAD_DELAY': 1,
    }

    def parse(self, response):
        products = response.css('div[data-testid="product-card"], article, div[class*="product"]')

        for product in products:
            yield {
                'name': product.css('h3::text, [class*="name"]::text').get(),
                'price': product.css('[class*="price"]::text, span::text').get(),
                'link': response.urljoin(product.css('a::attr(href)').get() or ''),
            }

        next_page = response.css('a[rel="next"]::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)


if __name__ == "__main__":
    process = CrawlerProcess(settings={
        'FEED_FORMAT': 'csv',
        'FEED_URI': 'divan.csv',
        'FEED_EXPORT_ENCODING': 'utf-8-sig',
        'FEED_EXPORT_DELIMITER': ';',  # 🔥 ПРАВИЛЬНОЕ название настройки!
        'FEED_EXPORT_FIELDS': ['name', 'price', 'link'],
    })

    process.crawl(DivanSpider)
    process.start()

    print("\n✅ Готово! Откройте файл 'divan.csv' в Excel")