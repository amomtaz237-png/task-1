import scrapy


class BooksSpider(scrapy.Spider):

    name = "books"

    allowed_domains = ["books.toscrape.com"]

    start_urls = [
        "https://books.toscrape.com/catalogue/page-1.html"
    ]

    def parse(self, response):

        books = response.css("article.product_pod")

        for book in books:

            relative_url = book.css("h3 a::attr(href)").get()

            full_url = response.urljoin(relative_url)

            yield scrapy.Request(
                url=full_url,
                callback=self.parse_book,
                meta={
                    "page_number": response.url.split("page-")[-1].split(".")[0]
                }
            )

        next_page = response.css("li.next a::attr(href)").get()

        if next_page:
            next_page_url = response.urljoin(next_page)

            yield scrapy.Request(
                url=next_page_url,
                callback=self.parse
            )

    def parse_book(self, response):

        title = response.css("div.product_main h1::text").get()

        price = response.css("p.price_color::text").get()

        availability = response.css(
            "p.instock.availability::text"
        ).getall()

        availability = "".join(availability).strip()

        description = response.css(
            "#product_description ~ p::text"
        ).get()

        yield {
            "Page Number": response.meta["page_number"],
            "Book Name": title,
            "Price": price,
            "Availability": availability,
            "Description": description
        }
