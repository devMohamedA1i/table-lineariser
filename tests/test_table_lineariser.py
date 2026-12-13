from rag_table_lineariser import linearise, parse_markdown_tables


def test_csv():
    chunks = linearise("city,pop\nLisbon,500\nPorto,200\n", "csv")
    assert chunks[0]["text"] == "city: Lisbon | pop: 500\ncity: Porto | pop: 200"


def test_markdown_table():
    md = "| name | role |\n|---|---|\n| Ada | eng |\n"
    assert parse_markdown_tables(md) == [[["name", "role"], ["Ada", "eng"]]]


def test_html_table():
    html = "<table><tr><th>a</th><th>b</th></tr><tr><td>1</td><td>2</td></tr></table>"
    chunks = linearise(html, "html")
    assert chunks[0]["rows"] == ["a: 1 | b: 2"]


def test_chunking_rows():
    text = "h\n" + "\n".join(str(i) for i in range(25))
    chunks = linearise(text, "csv", max_rows_per_chunk=10)
    assert [c["row_end"] - c["row_start"] for c in chunks] == [10, 10, 5]
