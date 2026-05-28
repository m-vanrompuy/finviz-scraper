"""
FinViz Screener Scraper
-----------------------
Scraped de top 20 tickers van FinViz voor elke combinatie van:
  - Market cap: Small, Mid, Large
  - Timeframe: 1W, 1M, 3M, 6M, 1Y

Output: één CSV bestand met 15 kolommen (één per tab in je Google Sheet)

HOE INSTALLEREN (eenmalig):
  pip install beautifulsoup4 curl-cffi

HOE DRAAIEN:
  python3 finviz_scraper.py
"""

from curl_cffi import requests as cffi_requests
import re
import csv
import time

# ---------------------------------------------------------------
# CONFIGURATIE: alle 15 combinaties (tab_naam -> finviz URL)
# ---------------------------------------------------------------
TABS = {
    # --- 1 Week ---
    "1W":  "https://finviz.com/screener.ashx?v=141&f=cap_small&o=-perf1w",
    "1W2": "https://finviz.com/screener.ashx?v=141&f=cap_mid&o=-perf1w",
    "1W3": "https://finviz.com/screener.ashx?v=141&f=cap_large&o=-perf1w",
    "1W4": "https://finviz.com/screener?v=141&f=cap_mega&o=-perf1w",

    # --- 1 Month ---
    "1M":  "https://finviz.com/screener.ashx?v=141&f=cap_small&o=-perf4w",
    "1M2": "https://finviz.com/screener.ashx?v=141&f=cap_mid&o=-perf4w",
    "1M3": "https://finviz.com/screener.ashx?v=141&f=cap_large&o=-perf4w",
    "1M4": "https://finviz.com/screener?v=141&f=cap_mega&o=-perf4w",

    # --- 1 Kwartaal (3 maanden) ---
    "3M":  "https://finviz.com/screener.ashx?v=141&f=cap_small&o=-perf13w",
    "3M2": "https://finviz.com/screener.ashx?v=141&f=cap_mid&o=-perf13w",
    "3M3": "https://finviz.com/screener.ashx?v=141&f=cap_large&o=-perf13w",
    "3M4": "https://finviz.com/screener?v=141&f=cap_mega&o=-perf13w",

    # --- Half year (6 maanden) ---
    "6M":  "https://finviz.com/screener.ashx?v=141&f=cap_small&o=-perf26w",
    "6M2": "https://finviz.com/screener.ashx?v=141&f=cap_mid&o=-perf26w",
    "6M3": "https://finviz.com/screener.ashx?v=141&f=cap_large&o=-perf26w",
    "6M4": "https://finviz.com/screener?v=141&f=cap_mega&o=-perf26w",

    # --- 1 Jaar ---
    "1Y":  "https://finviz.com/screener.ashx?v=141&f=cap_small&o=-perf52w",
    "1Y2": "https://finviz.com/screener.ashx?v=141&f=cap_mid&o=-perf52w",
    "1Y3": "https://finviz.com/screener.ashx?v=141&f=cap_large&o=-perf52w",
    "1Y4": "https://finviz.com/screener?v=141&f=cap_mega&o=-perf52w",
}

TOP_N = 20  # hoeveel tickers per tab

# ---------------------------------------------------------------
# STAP 1: één pagina fetchen
# ---------------------------------------------------------------
def fetch_page(url):
    """
    Haalt de HTML op van een FinViz URL.
    'impersonate=chrome' zorgt dat we niet geblokkeerd worden.
    """
    response = cffi_requests.get(url, impersonate="chrome", timeout=15)
    response.raise_for_status()
    return response.text


# ---------------------------------------------------------------
# STAP 2: tickers uit de HTML halen
# ---------------------------------------------------------------
def parse_tickers(html):
    """
    FinViz verbergt een handige lijst in een HTML comment onderaan de pagina:

        <!-- TS
        PCLA|12.00|4439234
        OPTX|11.42|1596452
        ...
        TE -->

    Elke regel bevat: TICKER|prijs|volume
    Wij pakken enkel het ticker-deel (voor het eerste |).

    We gebruiken een 'regular expression' (regex) om dit blok te vinden.
    re.search zoekt naar het patroon '<!-- TS ... TE -->' in de HTML.
    DOTALL betekent: '.' mag ook newlines matchen.
    """
    match = re.search(r'<!-- TS\n(.*?)\nTE -->', html, re.DOTALL)

    if not match:
        return []  # patroon niet gevonden, lege lijst teruggeven

    # match.group(1) is alles tussen <!-- TS\n en \nTE -->
    # Bijvoorbeeld: "PCLA|12.00|4439234\nOPTX|11.42|1596452\n..."
    block = match.group(1)

    tickers = []
    for line in block.strip().split('\n'):
        line = line.strip()
        if line:
            # split op '|' en pak het eerste deel (de ticker)
            ticker = line.split('|')[0]
            tickers.append(ticker)

    return tickers


# ---------------------------------------------------------------
# STAP 3: alle tabs scrapen
# ---------------------------------------------------------------
def scrape_all_tabs():
    results = {}
    total = len(TABS)

    for i, (tab_name, url) in enumerate(TABS.items(), start=1):
        print(f"[{i}/{total}] Scraping {tab_name}...", end=" ", flush=True)

        try:
            html = fetch_page(url)
            tickers = parse_tickers(html)
            results[tab_name] = tickers[:TOP_N]
            print(f"OK  ->  {', '.join(results[tab_name][:5])}...")

        except Exception as e:
            print(f"FOUT: {e}")
            results[tab_name] = []

        if i < total:
            time.sleep(1.5)

    return results


# ---------------------------------------------------------------
# STAP 4: opslaan als CSV
# ---------------------------------------------------------------
def save_to_csv(results, output_file="finviz_tickers.csv"):
    tab_names = list(results.keys())

    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(tab_names)  # header rij

        for row_index in range(TOP_N):
            row = []
            for tab in tab_names:
                tickers = results[tab]
                row.append(tickers[row_index] if row_index < len(tickers) else "")
            writer.writerow(row)

    print(f"\nOpgeslagen als: {output_file}")


# ---------------------------------------------------------------
# HOOFDPROGRAMMA
# ---------------------------------------------------------------
if __name__ == "__main__":
    print("=== FinViz Ticker Scraper ===")
    print(f"Scraping top {TOP_N} tickers voor {len(TABS)} tabs...\n")

    data = scrape_all_tabs()
    save_to_csv(data)

    print("\nKlaar! Open 'finviz_tickers.csv' en kopieer elke kolom naar de juiste tab in je Google Sheet.")