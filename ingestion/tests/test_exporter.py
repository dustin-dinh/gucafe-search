import csv

from ingestion.exporters.csv_exporter import write_csv
from ingestion.models import FINAL_COLUMNS, candidate


def test_csv_has_utf8_bom_and_exact_column_order(tmp_path) -> None:
    path = tmp_path / "candidates.csv"
    write_csv([candidate(canonical_name="Cà phê Mây")], path)
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.reader(file))
    assert rows[0] == FINAL_COLUMNS
    assert rows[1][FINAL_COLUMNS.index("canonical_name")] == "Cà phê Mây"


def test_csv_flattens_lists_and_newlines(tmp_path) -> None:
    path = tmp_path / "candidates.csv"
    write_csv(
        [
            candidate(
                canonical_name="Mây\nCoffee",
                classification_reasons=["OSM amenity=cafe", "Nguồn mở"],
            )
        ],
        path,
    )
    content = path.read_text(encoding="utf-8-sig")
    assert "Mây Coffee" in content
    assert "OSM amenity=cafe|Nguồn mở" in content
