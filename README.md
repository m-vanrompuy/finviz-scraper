# FinViz Ticker Scraper

Scraped de top 20 tickers van FinViz voor 5 timeframes x 3 market caps.
Output: finviz_tickers.csv (15 kolommen, één per tab in de Google Sheet)

## Vereisten
- Python 3 (https://www.python.org/downloads/)

## Installatie (één keer)
pip install beautifulsoup4 curl-cffi

## Draaien
python finviz_scraper.py

## Output
Er verschijnt een finviz_tickers.csv in dezelfde map.
Kopieer elke kolom naar de juiste tab in de Google Sheet.