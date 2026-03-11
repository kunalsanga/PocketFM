# 📚 Amazon Kindle Best Sellers Scraper

A Python web scraper that collects detailed information about the **Top 100 Best-Selling Romance books** from Amazon's Kindle Store. The scraper uses **Selenium** for full JavaScript rendering to bypass lazy-loading and bot detection, ensuring all 100 books are captured with complete details.

---

## 🎯 Features

- Scrapes **all 100 books** from Amazon's Best Sellers list (across 2 pages)
- Extracts detailed metadata for each book:
  - 📖 **Title** & **Author**
  - ⭐ **Rating** & **Reviews**
  - 💰 **Price** (Kindle edition)
  - 📝 **Description** (full book summary)
  - 🏢 **Publisher**
  - 📅 **Publication Date**
  - 🔗 **Direct Amazon URL**
- Uses **Selenium with headless Chrome** for JavaScript-rendered content
- Anti-detection measures (realistic User-Agent, hidden webdriver flags)
- Polite scraping with randomized delays between requests
- Exports data to a clean **CSV file**

---

## 🗂️ Project Structure

```
PocketFM/
├── pocketfm.py                   # Main scraper script
├── kindle_romance_top100.csv     # Output CSV with scraped data
├── PocketFM.ipynb                # Original Colab notebook (reference)
└── README.md                     # Project documentation
```

---

## 📦 Requirements

- **Python 3.8+**
- Google Chrome browser installed

### Python Packages

| Package | Purpose |
|---------|---------|
| `selenium` | Browser automation for JavaScript rendering |
| `webdriver-manager` | Automatic ChromeDriver management |
| `beautifulsoup4` | HTML parsing |
| `lxml` | Fast HTML parser backend |
| `pandas` | Data manipulation and CSV export |

---

## ⚙️ Installation

1. **Clone or download** this repository:
   ```bash
   git clone https://github.com/your-username/PocketFM.git
   cd PocketFM
   ```

2. **Install dependencies:**
   ```bash
   pip install selenium webdriver-manager beautifulsoup4 lxml pandas
   ```

3. Make sure **Google Chrome** is installed on your system.

---

## 🚀 Usage

Run the scraper:

```bash
python pocketfm.py
```

The script will:

1. **Step 1/2** — Open a headless Chrome browser, load both pages of the Best Sellers list, scroll to trigger lazy-loading, and extract basic info for all 100 books.

2. **Step 2/2** — Visit each book's individual Amazon page to scrape the description, publisher, and publication date.

3. **Save** the results to `kindle_romance_top100.csv`.

### Expected Output

```
============================================================
  Amazon Best Sellers Scraper – Kindle Romance (Top 100)
============================================================

🔍 Step 1/2: Scraping listing pages …
📄 Scraping listing page 1 …
  Found 50 books on page 1
📄 Scraping listing page 2 …
  Found 50 books on page 2

✅ Collected 100 books from listing pages.

🔍 Step 2/2: Fetching individual book details …
  📖 [1/100] In Her Own League: A Windy City Series Spinoff…
  📖 [2/100] Mistakes Were Made (Story Lake Book 2)…
  ...
  📖 [100/100] What She Saw…

💾 Saved 100 books to 'kindle_romance_top100.csv'

============================================================
  Summary
============================================================
  Total books scraped   : 100
  Books with price      : 100
  Books with description: 100
  Books with publisher  : 83
  Books with pub date   : 100
============================================================

Done! ✅
```

> ⏱️ **Runtime:** ~8–10 minutes (due to polite delays between requests)

---

## 📊 Output Format

The output CSV (`kindle_romance_top100.csv`) contains the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| `Rank` | Position in the Best Sellers list | `1` |
| `Title` | Book title | `In Her Own League` |
| `Author` | Author name | `Liz Tomforde` |
| `Rating` | Star rating (out of 5) | `4.7` |
| `Reviews` | Number of customer reviews | `6946` |
| `Price` | Kindle edition price | `INR 459.42` |
| `Description` | Full book description | `As the first female team owner...` |
| `Publisher` | Publisher name | `Independently published` |
| `Publication Date` | Date of publication | `February 24, 2026` |
| `URL` | Direct link to the book on Amazon | `https://www.amazon.com/...` |

---

## 🔧 How It Works

### Architecture

```
┌──────────────────────────────┐
│      Selenium (Chrome)       │
│   Headless Browser Driver    │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│   Step 1: Listing Pages      │
│   (2 pages × 50 books)       │
│   • Load page with JS        │
│   • Scroll to lazy-load      │
│   • Parse with BeautifulSoup │
└──────────┬───────────────────┘
           │ 100 books with basic info
           ▼
┌──────────────────────────────┐
│   Step 2: Detail Pages       │
│   (100 individual pages)     │
│   • Visit each book URL      │
│   • Extract description      │
│   • Extract publisher        │
│   • Extract publication date │
│   • Fallback price lookup    │
└──────────┬───────────────────┘
           │ Enriched data
           ▼
┌──────────────────────────────┐
│   Export to CSV (Pandas)     │
│   kindle_romance_top100.csv  │
└──────────────────────────────┘
```

### Key Technical Decisions

| Challenge | Solution |
|-----------|----------|
| Amazon lazy-loads books (only ~30 in static HTML) | **Selenium** renders JavaScript + scrolls to load all 50 per page |
| Amazon blocks `requests` on book detail pages (captcha) | Reuses the **same Selenium session** for detail pages |
| Amazon uses different HTML layouts for different books | **5 fallback CSS selector strategies** for publisher/pub date |
| Bot detection via webdriver flag | **Anti-detection**: hides `navigator.webdriver`, excludes automation switches |
| CSV might be locked (open in Excel) | **PermissionError** handling with timestamped fallback filename |

---

## ⚠️ Disclaimer

This scraper is built for **educational and research purposes only**. Please:

- Respect Amazon's [Terms of Service](https://www.amazon.com/gp/help/customer/display.html?nodeId=508088)
- Use responsibly and avoid excessive scraping
- The script includes polite delays (1.5–3s between requests) to minimize server load
- Data collected should be used in compliance with applicable laws

---

## 📜 License

This project is open-source and available under the [MIT License](https://opensource.org/licenses/MIT).

---

## 🙋 Author

**Kunal Sanga**

---

*Built with Python, Selenium, BeautifulSoup & Pandas*
