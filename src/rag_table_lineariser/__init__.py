"""Table linearisation for retrieval."""

from .core import linearise, parse_csv_table, parse_html_tables, parse_markdown_tables, row_chunks

__version__ = "0.1.0"
__all__ = [
    "linearise",
    "parse_csv_table",
    "parse_html_tables",
    "parse_markdown_tables",
    "row_chunks",
]
