import argparse
from datetime import datetime
import logging
import os
import sys

from pipeline import run_pipeline
from promoter_analysis import analyze_promoter_buying


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def main() -> None:
    setup_logging()
    logger = logging.getLogger(__name__)

    parser = argparse.ArgumentParser(
        description=(
            "End-to-end NSE Insider Trading pipeline: parses iXBRL/HTML disclosures "
            "and consolidates promoter market purchases >= ₹1 Crore."
        )
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Path to the raw NSE insider trading CSV file.",
    )
    parser.add_argument(
        "-d",
        "--output-dir",
        default=".",
        help="Directory where intermediate and final CSV files will be saved (default: current directory).",
    )
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    flattened_csv = os.path.join(
        args.output_dir, f"flattened_insider_trades-{timestamp}.csv"
    )
    final_csv = os.path.join(
        args.output_dir, f"qualifying_promoter_buying-{timestamp}.csv"
    )

    logger.info("=== Stage 1: Fetching & Flattening NSE Disclosures ===")
    run_pipeline(input_csv_path=args.input, output_csv_path=flattened_csv)

    logger.info("=== Stage 2: Consolidating Promoter Buying (>= ₹1 Crore) ===")
    analyze_promoter_buying(input_csv=flattened_csv, output_csv=final_csv)

    logger.info("Pipeline finished successfully.")
    logger.info("Intermediate file : %s", flattened_csv)
    logger.info("Final output file : %s", final_csv)


if __name__ == "__main__":
    main()

# python3 main.py --input nse_insider_input.csv
