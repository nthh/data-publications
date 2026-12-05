"""Bounded fixture tests for the station index."""
import datetime
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

import stations_index as si

ROWS = [
    ["1308:UT:SNTL", "Atwater ", "UT", "SNTL", 40.59124, -111.63775, 8750.0, "Salt Lake", "2100-01-01 00:00"],
    ["907:UT:SNTL", "Agua Canyon", "UT", "SNTL", 37.52217, -112.27118, 8890.0, "Kane", "2100-01-01 00:00"],
    ["1:UT:SNTL", "Retired", "UT", "SNTL", 40.0, -111.0, 7000.0, "Utah", "2010-01-01 00:00"],
    ["3:UT:SNOW", "A course", "UT", "SNOW", 40.1, -111.1, 8000.0, "Utah", "2100-01-01 00:00"],
    ["4:CO:SCAN", "Colorado scan", "CO", "SCAN", 39.0, -106.0, None, None, "2100-01-01 00:00"],
]


def write_fixture(path: Path) -> None:
    cols = {c: [r[i] for r in ROWS] for i, c in enumerate(si.COLUMNS)}
    pq.write_table(pa.table(cols), path)


class StationsIndexTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.parquet = Path(self.tmp.name) / "stations.parquet"
        write_fixture(self.parquet)

    def tearDown(self):
        self.tmp.cleanup()

    def test_keeps_active_telemetry_stations_sorted_by_id(self):
        idx = si.build_index(self.parquet, datetime.date(2026, 12, 5))
        self.assertEqual([s["id"] for s in idx["stations"]], ["1308:UT:SNTL", "4:CO:SCAN", "907:UT:SNTL"])
        self.assertEqual(idx["count"], 3)
        self.assertEqual(idx["stations"][0]["name"], "Atwater")
        self.assertEqual(idx["stations"][0]["lngLat"], [-111.63775, 40.59124])
        self.assertIsNone(idx["stations"][1]["elevationFt"])

    def test_version_names_the_parquet_it_came_from(self):
        data = self.parquet.read_bytes()
        v = si.build_index(self.parquet, datetime.date(2026, 12, 5))["version"]
        self.assertEqual(v["sha256"], hashlib.sha256(data).hexdigest())
        self.assertEqual((v["bytes"], v["rows"], v["built_on"]), (len(data), len(ROWS), "2026-12-05"))

    def test_same_parquet_and_date_same_bytes(self):
        a, b = Path(self.tmp.name) / "a.json", Path(self.tmp.name) / "b.json"
        si.write_index(self.parquet, a, datetime.date(2026, 12, 5))
        si.write_index(self.parquet, b, datetime.date(2026, 12, 5))
        self.assertEqual(a.read_bytes(), b.read_bytes())
        self.assertEqual(json.loads(a.read_text())["format"], si.FORMAT)


if __name__ == "__main__":
    unittest.main()
