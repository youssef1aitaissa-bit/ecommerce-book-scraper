# Automated Web Scraper for E-commerce Price Monitoring

A production-ready Web Scraper built in Python to extract product data from an e-commerce platform. This project demonstrates end-to-end data extraction, cleaning, and structured storage.

## 🚀 Features
- **Dynamic Scraping:** Extracts Book Title, Price, Star Ratings, and Stock Availability.
- **Data Cleaning:** Transformed raw price strings into clean floating-point numbers.
- **Structured Export:** Saves and organizes the unstructured web data into a clean CSV format using Pandas.

## 🛠️ Tech Stack
- **Language:** Python 3
- **Libraries:** BeautifulSoup4, Requests, Pandas

## 📊 Sample Output Data
The extracted dataset is stored in `books_portfolio.csv`. Here is a preview of the clean data:
- **Total items scraped:** 20 books
- **Attributes captured:** Title, Price (£), Availability, Star Rating
