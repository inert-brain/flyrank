# The Polite Scraper

A polite scraping pipeline for [Books to Scrape](https://books.toscrape.com/) built for FlyRank Internship Week 5 (Assignment A9).

## Target classification

- **Target site:** `https://books.toscrape.com`
- **Why:** To learn about scraping websites politely. Books to Scrape is a public sandbox built specifically for practicing web scraping (as confirmed on `toscrape.com`), which makes it appropriate to automate here.
- **Scope (how much):** The first 3 catalogue pages only (60 book detail pages).
- **Data collected:** Book metadata as text — `title`, `product_url`, `price_text`, `availability_text`, `rating_text`, `description`, `source_page`, and `fetched_at` (no images).
- **`robots.txt` result:** No robots file found (`HTTP/2 404`). A missing `robots.txt` file is not permission; it is just a missing file.

I will not reuse this code on another site without checking its rules and terms first.

### `robots.txt` check

```http
curl -i https://books.toscrape.com/robots.txt
HTTP/2 404
date: Thu, 31 Dec 2026 10:09:43 GMT
content-type: text/html
content-length: 153
strict-transport-security: max-age=0; includeSubDomains; preload

<html>
<head><title>404 Not Found</title></head>
<body>
<center><h1>404 Not Found</h1></center>
<hr><center>nginx/1.21.6</center>
</body>
```
