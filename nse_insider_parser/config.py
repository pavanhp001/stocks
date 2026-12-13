

import os

BASE_URL = "https://www.nseindia.com"
INIT_COOKIE_URL = "https://nseindia.com"

PARENT_COLUMNS = [
    "SYMBOL",
    "COMPANY NAME",
    "REGULATION",
    "DETAILS",
    "TYPE OF SUBMISSION",
    "REVISION",
    "REMARKS",
    "BROADCAST DATE/TIME",
    "XBRL",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/128.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Referer": INIT_COOKIE_URL,
}

# Rate limiting & Retry config
MIN_DELAY_SEC = 1.5
MAX_DELAY_SEC = 3.0
MAX_RETRIES = 4
BACKOFF_FACTOR = 1.5
REQUEST_TIMEOUT = 20
COOKIE_REFRESH_INTERVAL = 50  # Refresh session cookies every N requests


GENERAL_INFO_COLUMNS = [
    "Scrip_Code",
    "NSE_Symbol",
    "MSEI_Symbol",
    "Name_of_Signatory",
    "Designation_of_Signatory",
    "Place",
    "Date_of_Filing",
    "ISIN_Code",
    "Disclosure_Regulation",
    "Revised_Filing",
]

TRANSACTION_COLUMNS = [
    "Sr_No",
    "Type_of_Instrument",
    "Description_of_Instrument",
    "Category_of_Person",
    "Name_of_Person",
    "CIN_DIN",
    "Prior_No_of_Securities",
    "Prior_Shareholding_Pct",
    "Trans_No_of_Securities",
    "Trans_Value_INR",
    "Transaction_Type",
    "Post_No_of_Securities",
    "Post_Shareholding_Pct",
    "Allotment_From_Date",
    "Allotment_To_Date",
    "Mode_of_Acquisition",
    "Date_of_Intimation",
    "Derivative_Type_of_Contract",
    "Derivative_Contract_Specs",
    "Derivative_Buy_Notional_Value",
    "Derivative_Buy_No_of_Units",
    "Derivative_Sell_Notional_Value",
    "Derivative_Sell_No_of_Units",
    "Exchange",
    "Notes",
]

OUTPUT_COLUMNS = PARENT_COLUMNS + GENERAL_INFO_COLUMNS + TRANSACTION_COLUMNS
