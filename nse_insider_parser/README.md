# NSE India Insider Trading Parser & Promoter Buying Analyzer

A modular Python pipeline that fetches SEBI Prohibition of Insider Trading (PIT) iXBRL/HTML disclosures from NSE India (`nseindia.com` & `nsearchives.nseindia.com`), flattens nested multi-level disclosure tables into structured CSV data, and consolidates significant promoter market purchases (≥ ₹1 Crore).

---

## Features

* **Resilient NSE HTTP Client:** Maintains persistent `requests.Session` cookies across `nseindia.com` and `nsearchives.nseindia.com`, with randomized rate-limiting jitter, exponential backoff retries, and automatic session refreshes on `401`/`403` responses.
* **iXBRL / HTML Disclosure Parsing:** Extracts company-level **General Information** (`Scrip Code`, `ISIN`, `Signatory`, `Date of Filing`), resolves footnote references (`Textual Information(N)`), and flattens all 25 PIT transaction columns across multi-level merged headers.
* **Encoding Auto-Detection:** Validates input files against `.xlsx` binary formats and automatically detects `utf-8-sig`, `cp1252`, or `latin-1` CSV encodings.
* **Promoter Buying Consolidation:** Deduplicates records, filters for **Promoter** / **Promoter Group** **Market Purchase** transactions, aggregates cumulative securities and investment values per company, filters for ≥ ₹1,00,00,000 (₹1 Crore), and exports a sorted summary report.

---

## Project Structure

```text
nse_insider_parser/
├── main.py                 # End-to-end CLI entrypoint with timestamped outputs
├── config.py               # Headers, rate limits, retry settings, and CSV schemas
├── http_client.py          # NSE session management, cookie warm-up, and retries
├── html_parser.py          # BeautifulSoup (lxml) iXBRL table & metadata parser
├── pipeline.py             # Stage 1: Fetches URLs and writes flattened CSV
├── promoter_analysis.py    # Stage 2: Filters, consolidates, and ranks promoter buys
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

---

## Prerequisites & Installation

1. **Python 3.9+** is recommended.
2. Install required packages:

```bash
python3 -m pip install -r requirements.txt
```

*(Note: Ensure `pandas` is also installed for Stage 2 analysis: `python3 -m pip install pandas`)*

### `requirements.txt`
```text
requests>=2.31.0
beautifulsoup4>=4.12.2
lxml>=4.9.3
urllib3>=2.0.0
pandas>=2.0.0
```

---

## Input CSV Format

Export the Insider Trading corporate filings table from NSE India as a **CSV** file containing the following headers:

* `SYMBOL`
* `COMPANY NAME`
* `REGULATION`
* `DETAILS` *(Primary URL to the iXBRL/HTML disclosure page)*
* `TYPE OF SUBMISSION`
* `REVISION`
* `REMARKS`
* `BROADCAST DATE/TIME`
* `XBRL` *(Fallback URL if `DETAILS` is empty)*

---

## Usage

### Run the Complete End-to-End Pipeline
Execute `main.py` to run both extraction and consolidation in a single step:

```bash
python3 main.py --input nse_insider_input.csv
```

To save outputs inside a dedicated folder:

```bash
python3 main.py --input nse_insider_input.csv --output-dir output
```

### Generated Output Files
Each run produces two timestamped UTF-8 CSV files (`YYYYMMDD_HHMMSS`):

1. **Intermediate Flattened Disclosures (`flattened_insider_trades-{timestamp}.csv`)**
   Combines all 9 parent CSV columns, 10 General Information fields, and 25 PIT transaction fields (44 columns total) for every parsed transaction row.
2. **Final Qualifying Promoter Report (`qualifying_promoter_buying-{timestamp}.csv`)**
   Contains companies with cumulative promoter market purchases $\ge ₹1\text{ Crore}$, sorted descending by investment value:

| Column | Description |
| :--- | :--- |
| `Symbol` | NSE company trading symbol |
| `Total Securities Acquired` | Sum of securities acquired across qualifying purchases |
| `Total Investment Value` | Cumulative investment value in INR ($\ge ₹1,00,00,000$) |

---

## Business Logic (Stage 2 Consolidation)

1. **Deduplication:** Removes exact duplicate transaction records to prevent double-counting.
2. **Category Filter:** Retains only `Promoter` and `Promoter Group` filings.
3. **Acquisition Mode Filter:** Retains only `Market Purchase` buy transactions (excluding ESOPs, gifts, off-market transfers, and sales).
4. **Company Aggregation:** Groups qualifying purchases by `Symbol` and sums `No of Securities` and `Value of Securities Acquired`.
5. **Threshold Filter:** Keeps only companies where consolidated `Total Investment Value >= 10,000,000` ($₹1\text{ Crore}$).
6. **Ranking:** Sorts qualifying companies in descending order of `Total Investment Value`.

---

## Running Stage 2 Standalone

If you already have a flattened CSV and want to re-run only the promoter consolidation logic:

```bash
python3 promoter_analysis.py --input flattened_insider_trades-20261213_220000.csv --output qualifying_promoter_buying.csv
```
