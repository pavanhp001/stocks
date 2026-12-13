import re
from typing import Dict, List, Tuple
from bs4 import BeautifulSoup, Tag
import config

GENERAL_FIELD_MAP = {
    "scrip code": "Scrip_Code",
    "nse symbol": "NSE_Symbol",
    "msei symbol": "MSEI_Symbol",
    "name of the signatory": "Name_of_Signatory",
    "designation of signatory": "Designation_of_Signatory",
    "place": "Place",
    "date of filing": "Date_of_Filing",
    "isin code": "ISIN_Code",
    "disclosure under regulation": "Disclosure_Regulation",
    "revised filing": "Revised_Filing",
}


def _clean_text(text: str) -> str:
    if not text:
        return ""
    cleaned = re.sub(r"\s+", " ", text.replace("\xa0", " ")).strip()
    return "" if cleaned in ("-", "NA", "N.A.", "Nil") else cleaned


def _extract_general_info(soup: BeautifulSoup) -> Dict[str, str]:
    """Extracts company and filing metadata from the General Information table."""
    general_data = {col: "" for col in config.GENERAL_INFO_COLUMNS}

    for tr in soup.find_all("tr"):
        cells = tr.find_all(["td", "th"], recursive=False)
        if len(cells) == 2:
            label = _clean_text(cells[0].get_text()).lower()
            value = _clean_text(cells[1].get_text())
            if label in GENERAL_FIELD_MAP:
                general_data[GENERAL_FIELD_MAP[label]] = value

    return general_data


def _extract_text_blocks(soup: BeautifulSoup) -> Dict[str, str]:
    """Maps footnote keys (e.g., 'Textual Information(1)') to their full note text."""
    notes_map: Dict[str, str] = {}
    for tr in soup.find_all("tr"):
        cells = tr.find_all(["td", "th"], recursive=False)
        if len(cells) == 2:
            key = _clean_text(cells[0].get_text())
            val = _clean_text(cells[1].get_text())
            if key.lower().startswith("textual information"):
                notes_map[key] = val
    return notes_map


def _find_disclosure_table(soup: BeautifulSoup) -> Tag:
    """Finds the innermost SEBI PIT disclosure table."""
    keywords = ("type of instrument", "cin / din", "mode of acquisition")
    candidates = []

    for table in soup.find_all("table"):
        text_lower = table.get_text(" ", strip=True).lower()
        if all(kw in text_lower for kw in keywords):
            nested_tables = len(table.find_all("table"))
            candidates.append((nested_tables, len(table.find_all("tr")), table))

    if not candidates:
        raise ValueError("PIT disclosure table not found in HTML.")

    candidates.sort(key=lambda item: (item[0], -item[1]))
    return candidates[0][2]


def _expand_row_cells(cells: List[Tag]) -> List[str]:
    """Extracts cell text while respecting colspan attributes."""
    row_values: List[str] = []
    for cell in cells:
        text = _clean_text(cell.get_text())
        colspan = int(cell.get("colspan", 1))
        row_values.append(text)
        if colspan > 1:
            row_values.extend([""] * (colspan - 1))
    return row_values


def parse_insider_html(html_content: str) -> Tuple[Dict[str, str], List[Dict[str, str]]]:
    """Parses General Information metadata and all PIT transaction rows."""
    soup = BeautifulSoup(html_content, "lxml")
    general_info = _extract_general_info(soup)
    target_table = _find_disclosure_table(soup)
    notes_lookup = _extract_text_blocks(soup)

    extracted_rows: List[Dict[str, str]] = []
    expected_len = len(config.TRANSACTION_COLUMNS)

    for tr in target_table.find_all("tr"):
        cells = tr.find_all(["td", "th"], recursive=False)
        if len(cells) < 10 or any(c.name == "th" for c in cells):
            continue

        values = _expand_row_cells(cells)
        if not values or not re.match(r"^\d+\.?$", values[0]):
            continue

        if len(values) < expected_len:
            values.extend([""] * (expected_len - len(values)))

        row_dict = {
            col: values[idx] for idx, col in enumerate(config.TRANSACTION_COLUMNS)
        }

        note_ref = row_dict.get("Notes", "")
        if note_ref in notes_lookup:
            row_dict["Notes"] = notes_lookup[note_ref]

        extracted_rows.append(row_dict)

    return general_info, extracted_rows
