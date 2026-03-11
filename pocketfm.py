# -*- coding: utf-8 -*-
"""
Amazon Best Sellers Scraper - Kindle Store Romance (Top 100)
Uses Selenium throughout (listing pages + individual book pages)
to handle JavaScript-rendered content and avoid captcha blocks.

Output: kindle_romance_top100.csv
"""

import re
import time
import random
import datetime

import pandas as pd
from bs4 import BeautifulSoup

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


# ─── Configuration ───────────────────────────────────────────────────────────────

BASE_URL = "https://www.amazon.com/Best-Sellers-Kindle-Store-Paranormal-Romance/zgbs/digital-text/158566011"

PAGE_URLS = [
    BASE_URL,            # ranks 1-50
    BASE_URL + "?pg=2",  # ranks 51-100
]


# ─── Selenium driver ────────────────────────────────────────────────────────────

def create_driver():
    """Create a headless Chrome driver with stealth-ish settings."""
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--window-size=1920,1080")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)

    svc = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=svc, options=opts)

    # Hide webdriver flag
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {"source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"},
    )
    return driver


# ─── Step 1: Scrape listing pages ───────────────────────────────────────────────

def scrape_listing_pages(driver):
    """Load the Best Seller listing pages and extract all 100 books."""
    data = []
    rank = 0

    for page_num, url in enumerate(PAGE_URLS, 1):
        print(f"\n📄 Scraping listing page {page_num} …")
        driver.get(url)

        # Wait for grid to appear
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, ".zg-grid-general-faceout")
                )
            )
        except Exception:
            print(f"  ⚠ Timeout on page {page_num}")

        # Scroll to trigger lazy-loading
        for _ in range(8):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1.0)
        time.sleep(2)

        soup = BeautifulSoup(driver.page_source, "lxml")
        cards = soup.select(".zg-grid-general-faceout")
        print(f"  Found {len(cards)} books on page {page_num}")

        for card in cards:
            rank += 1
            title = author = rating = reviews = price = link = ""

            img = card.select_one("img")
            if img:
                title = img.get("alt", "")

            at = card.select_one(".a-size-small.a-link-child") or card.select_one("a.a-size-small") or card.select_one("span.a-size-small.a-color-base")
            if at:
                author = at.text.strip()

            rt = card.select_one(".a-icon-alt")
            if rt:
                rating = rt.text.split()[0]

            rv = card.select_one("a.a-size-small span") or card.select_one("span.a-size-small")
            if rv:
                raw = rv.text.strip().replace(",", "")
                if raw.isdigit():
                    reviews = raw

            pt = card.select_one(".p13n-sc-price") or card.select_one("span._cDEzb_p13n-sc-price_3mJ9Z") or card.select_one("span.a-color-price")
            if pt:
                price = pt.text.strip()

            lt = card.select_one("a.a-link-normal") or card.select_one("a")
            if lt and lt.get("href"):
                href = lt["href"]
                link = ("https://www.amazon.com" + href) if href.startswith("/") else href

            data.append(dict(Rank=rank, Title=title, Author=author, Rating=rating,
                             Reviews=reviews, Price=price, URL=link))

        time.sleep(random.uniform(2, 4))

    return data


# ─── Step 2: Scrape individual book details (using Selenium) ────────────────────

def scrape_book_details(driver, data):
    """
    Visit each book's page with the SAME Selenium browser to extract:
      - Description
      - Publisher
      - Publication Date
      - Price (fallback)
    """
    total = len(data)
    for i, book in enumerate(data):
        url = book.get("URL", "")
        if not url:
            continue

        print(f"  📖 [{i+1}/{total}] {book['Title'][:65]}…")

        try:
            driver.get(url)

            # Wait for the page body
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            time.sleep(random.uniform(1.5, 2.5))

            soup = BeautifulSoup(driver.page_source, "lxml")

            # ── Description ───────────────────────────────────────────
            description = ""
            for sel in [
                "#bookDescription_feature_div span",
                "#bookDescription_feature_div",
                "div[data-feature-name='bookDescription'] span",
                "#productDescription p",
            ]:
                tag = soup.select_one(sel)
                if tag and tag.get_text(strip=True):
                    description = tag.get_text(strip=True)
                    break

            # ── Publisher & Publication Date ───────────────────────────
            publisher = ""
            pub_date = ""

            # Strategy 1: detail bullets
            for li in soup.select("#detailBullets_feature_div li"):
                txt = li.get_text(" ", strip=True)
                if "Publisher" in txt and not publisher:
                    publisher = _clean(txt, "Publisher")
                if ("Publication date" in txt or "Publication Date" in txt) and not pub_date:
                    pub_date = _clean(txt, "Publication date")

            # Strategy 2: key-value table rows
            if not publisher or not pub_date:
                for row in soup.select("table.a-keyvalue tr"):
                    txt = row.get_text(" ", strip=True)
                    if "Publisher" in txt and not publisher:
                        publisher = _clean(txt, "Publisher")
                    if ("Publication date" in txt or "Publication Date" in txt) and not pub_date:
                        pub_date = _clean(txt, "Publication date")

            # Strategy 3: wrapper div bullets
            if not publisher or not pub_date:
                for span in soup.select("#detailBulletsWrapper_feature_div li span.a-list-item"):
                    txt = span.get_text(" ", strip=True)
                    if "Publisher" in txt and not publisher:
                        publisher = _clean(txt, "Publisher")
                    if ("Publication date" in txt or "Publication Date" in txt) and not pub_date:
                        pub_date = _clean(txt, "Publication date")

            # Strategy 4: Kindle-specific product details (rpiSummary)
            if not publisher or not pub_date:
                for li in soup.select("#rpiSummary_feature_div li, #rpiSummary li"):
                    txt = li.get_text(" ", strip=True)
                    if "Publisher" in txt and not publisher:
                        publisher = _clean(txt, "Publisher")
                    if ("Publication date" in txt or "Publication Date" in txt) and not pub_date:
                        pub_date = _clean(txt, "Publication date")

            # Strategy 5: "Print length", "Publisher", etc in new-style detail div
            if not publisher or not pub_date:
                for div in soup.select("div#detailsResi li, div.detail-bullet-list span.a-list-item"):
                    txt = div.get_text(" ", strip=True)
                    if "Publisher" in txt and not publisher:
                        publisher = _clean(txt, "Publisher")
                    if ("Publication date" in txt or "Publication Date" in txt) and not pub_date:
                        pub_date = _clean(txt, "Publication date")

            # ── Price fallback ────────────────────────────────────────
            if not book["Price"]:
                for sel in ["span.kindle-price span", "#kindle-price", "span.offer-price",
                            "#price", "span.a-color-price", "#newBuyBoxPrice"]:
                    ptag = soup.select_one(sel)
                    if ptag and ptag.get_text(strip=True):
                        book["Price"] = ptag.get_text(strip=True)
                        break

            book["Description"] = description
            book["Publisher"] = publisher
            book["Publication Date"] = pub_date

        except Exception as e:
            print(f"     ❌ Error: {e}")

        # Politeness delay
        time.sleep(random.uniform(1.0, 2.0))

    return data


def _clean(text, label):
    """Extract the value portion after a label like 'Publisher :' """
    text = text.replace("\u200e", "").replace("\u200f", "").replace("\u00a0", " ")
    parts = re.split(r"(?i)" + re.escape(label) + r"\s*:?\s*", text, maxsplit=1)
    return parts[1].strip() if len(parts) > 1 else text.strip()


# ─── Main ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("  Amazon Best Sellers Scraper – Kindle Romance (Top 100)")
    print("=" * 60)

    driver = create_driver()

    try:
        # Step 1 — listing pages
        print("\n🔍 Step 1/2: Scraping listing pages …")
        data = scrape_listing_pages(driver)
        print(f"\n✅ Collected {len(data)} books from listing pages.")

        # Step 2 — individual book details
        print("\n🔍 Step 2/2: Fetching individual book details …")
        data = scrape_book_details(driver, data)
    finally:
        driver.quit()

    # Build DataFrame
    df = pd.DataFrame(data)

    col_order = ["Rank", "Title", "Author", "Rating", "Reviews",
                 "Price", "Description", "Publisher", "Publication Date", "URL"]
    for c in col_order:
        if c not in df.columns:
            df[c] = ""
    df = df[col_order]

    # Save
    output_file = "kindle_romance_top100.csv"
    try:
        df.to_csv(output_file, index=False, encoding="utf-8-sig")
    except PermissionError:
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"kindle_romance_top100_{ts}.csv"
        df.to_csv(output_file, index=False, encoding="utf-8-sig")

    print(f"\n💾 Saved {len(df)} books to '{output_file}'")

    # Summary
    print("\n" + "=" * 60)
    print("  Summary")
    print("=" * 60)
    filled = lambda col: (df[col].fillna("").astype(str) != "").sum()
    print(f"  Total books scraped   : {len(df)}")
    print(f"  Books with price      : {filled('Price')}")
    print(f"  Books with description: {filled('Description')}")
    print(f"  Books with publisher  : {filled('Publisher')}")
    print(f"  Books with pub date   : {filled('Publication Date')}")
    print("=" * 60)
    print("\nDone! ✅")