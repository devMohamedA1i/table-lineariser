"""Convert tabular data into header-preserving retrieval chunks."""

from __future__ import annotations

import csv
import io
import re
from html.parser import HTMLParser


class _TableParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self.current_table = None
        self.current_row = None
        self.current_cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.current_table = []
        elif tag == "tr" and self.current_table is not None:
            self.current_row = []
        elif tag in {"td", "th"} and self.current_row is not None:
            self.current_cell = []

    def handle_endtag(self, tag):
        if tag in {"td", "th"} and self.current_cell is not None and self.current_row is not None:
            self.current_row.append(" ".join("".join(self.current_cell).split()))
            self.current_cell = None
        elif tag == "tr" and self.current_row is not None and self.current_table is not None:
            self.current_table.append(self.current_row)
            self.current_row = None
        elif tag == "table" and self.current_table is not None:
            self.tables.append(self.current_table)
            self.current_table = None

    def handle_data(self, data):
        if self.current_cell is not None:
            self.current_cell.append(data)


def parse_html_tables(html):
    parser = _TableParser()
    parser.feed(html)
    return parser.tables


def parse_markdown_tables(markdown):
    tables = []
    current = []
    for line in markdown.splitlines():
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if all(re.match(r"^:?-{3,}:?$", c) for c in cells):
                continue
            current.append(cells)
        else:
            if current:
                tables.append(current)
                current = []
    if current:
        tables.append(current)
    return tables


def parse_csv_table(text, delimiter=","):
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    return [row for row in reader if any(cell.strip() for cell in row)]


def row_chunks(table, table_index=0, max_rows_per_chunk=20):
    if not table:
        return []
    headers = [str(h).strip() or f"col{i}" for i, h in enumerate(table[0])]
    rows = table[1:]
    chunks = []
    for start in range(0, len(rows), max_rows_per_chunk):
        batch = rows[start : start + max_rows_per_chunk]
        lines = []
        for row in batch:
            pairs = []
            for index, header in enumerate(headers):
                value = row[index] if index < len(row) else ""
                pairs.append(f"{header}: {value}")
            lines.append(" | ".join(pairs))
        chunks.append(
            {
                "table_index": table_index,
                "headers": headers,
                "rows": lines,
                "text": "\n".join(lines),
                "row_start": start,
                "row_end": start + len(batch),
            }
        )
    return chunks


def linearise(text, input_format="csv", max_rows_per_chunk=20):
    if input_format == "csv":
        tables = [parse_csv_table(text)]
    elif input_format == "html":
        tables = parse_html_tables(text)
    elif input_format == "markdown":
        tables = parse_markdown_tables(text)
    else:
        raise ValueError("input_format must be csv, html, or markdown")
    out = []
    for index, table in enumerate(tables):
        out.extend(row_chunks(table, table_index=index, max_rows_per_chunk=max_rows_per_chunk))
    return out
