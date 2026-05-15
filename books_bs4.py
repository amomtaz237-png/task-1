import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"

books_data = []

for page in range(1, 51):

    print(f"Scraping Page {page}...")

    url = BASE_URL.format(page)

    response = requests.get(url)

    if response.status_code != 200:
        print(f"Failed on page {page}")
        continue

    soup = BeautifulSoup(response.text, "lxml")

    books = soup.find_all("article", class_="product_pod")

    for book in books:

        title = book.h3.a["title"]

        price = book.find("p", class_="price_color").text.strip()

        availability = book.find(
            "p",
            class_="instock availability"
        ).text.strip()

        relative_link = book.h3.a["href"]

        book_url = "https://books.toscrape.com/catalogue/" + relative_link.replace("../", "")

        book_response = requests.get(book_url)

        book_soup = BeautifulSoup(book_response.text, "lxml")

        description = "No description available"

        desc_section = book_soup.find("div", id="product_description")

        if desc_section:
            description = desc_section.find_next_sibling("p").text.strip()

        books_data.append({
            "Page Number": page,
            "Book Name": title,
            "Price": price,
            "Availability": availability,
            "Description": description
        })

        time.sleep(0.2)

df = pd.DataFrame(books_data)

df.to_csv("books_scraped_bs4.csv", index=False, encoding="utf-8-sig")

print("Scraping Completed Successfully!")
print(df.head())
