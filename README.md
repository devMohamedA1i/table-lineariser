# rag-table-lineariser

Converts CSV, HTML, and Markdown tables into header-preserving row chunks for retrieval.
A Python package for RAG pipelines and local search that runs locally, with a test suite designed to pass completely offline.

## Problem

Raw tables retrieved row-by-row lose their headers, so answers cannot attribute values. This lineariser rewrites each row as `header: value` pairs grouped into bounded chunks.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Linearise CSV:

```bash
rag-table-lineariser metrics.csv --format csv --max-rows 20 --json > chunks.json
```

3. Linearise Markdown/HTML tables with `--format markdown` or `--format html`.

## Architecture

Parsers normalize all three formats to string matrices. Each chunk repeats headers on every row (`city: Lisbon | pop: 500`) and groups up to `--max-rows` rows.

## Usage

```python
from rag_table_lineariser import linearise

chunks = linearise("city,pop\nLisbon,500\n", "csv")
print(chunks[0]["text"])
```

CLI flags: positional `input`, `--format {csv,html,markdown}`, `--max-rows`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
