import csv
import logging
from typing import Dict
import config
from http_client import NSEHttpClient
from html_parser import parse_insider_html

logger = logging.getLogger(__name__)


def _normalize_parent_row(raw_row: Dict[str, str]) -> Dict[str, str]:
    """Ensures case-insensitive matching for parent CSV headers."""
    upper_map = {
        k.strip().upper(): (v.strip() if v else "")
        for k, v in raw_row.items()
        if k
    }
    return {col: upper_map.get(col, "") for col in config.PARENT_COLUMNS}


def _detect_csv_encoding(file_path: str) -> str:
    """Checks for binary Excel files and falls back to cp1252 if UTF-8 fails."""
    with open(file_path, "rb") as f:
        header = f.read(4)
        if header.startswith(b"PK\x03\x04"):
            raise ValueError(
                f"'{file_path}' is an Excel (.xlsx) binary file, not a CSV. "
                "Please save/export it as a CSV file first."
            )

    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            with open(file_path, mode="r", encoding=enc) as f:
                f.read()
            return enc
        except UnicodeDecodeError:
            continue

    raise UnicodeDecodeError("utf-8", b"", 0, 1, f"Could not decode {file_path}")


def run_pipeline(input_csv_path: str, output_csv_path: str) -> None:
    """
    Reads the input NSE CSV, fetches each DETAILS/XBRL HTML page, extracts both
    General Information and PIT transaction rows, and writes flattened rows to a UTF-8 CSV.
    """
    client = NSEHttpClient()
    total_parent_rows = 0
    total_transactions = 0
    failed_urls = 0

    input_encoding = _detect_csv_encoding(input_csv_path)
    logger.info("Reading '%s' using encoding: %s", input_csv_path, input_encoding)

    with open(input_csv_path, mode="r", encoding=input_encoding, newline="") as infile, \
         open(output_csv_path, mode="w", encoding="utf-8", newline="") as outfile:

        reader = csv.DictReader(infile)
        writer = csv.DictWriter(outfile, fieldnames=config.OUTPUT_COLUMNS)
        writer.writeheader()

        for row_idx, raw_row in enumerate(reader, start=1):
            total_parent_rows += 1
            parent_meta = _normalize_parent_row(raw_row)

            target_url = parent_meta.get("DETAILS") or parent_meta.get("XBRL")
            symbol = parent_meta.get("SYMBOL", "UNKNOWN")

            if not target_url or not target_url.startswith("http"):
                logger.warning("Row %d (%s): Missing valid URL. Skipping.", row_idx, symbol)
                continue

            try:
                logger.info("Row %d (%s): Fetching %s", row_idx, symbol, target_url)
                html_text = client.fetch_html(target_url)
                general_info, transactions = parse_insider_html(html_text)

                if not transactions:
                    logger.warning("Row %d (%s): No transaction rows parsed.", row_idx, symbol)
                    continue

                for tx in transactions:
                    flattened_row = {**parent_meta, **general_info, **tx}
                    writer.writerow(flattened_row)
                    total_transactions += 1

                outfile.flush()

            except Exception as exc:
                failed_urls += 1
                logger.error("Row %d (%s): Error processing URL -> %s", row_idx, symbol, exc)

    logger.info(
        "Completed. Parent rows: %d | Extracted transactions: %d | Failed URLs: %d",
        total_parent_rows,
        total_transactions,
        failed_urls,
    )
