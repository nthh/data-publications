#!/usr/bin/env python3
"""Write stations.json, the small station index published beside stations.parquet.

stations.parquet holds every AWDB station (3.9k rows, 330 KB, with geometry). An app that
only needs to list the stations that report now by name (a search box, a picker) should not
read a parquet file to do it. stations.json is that list: the active telemetered stations
(SNTL, SNTLT, SCAN; the same population refresh.py refreshes) with name, position, elevation
and county, plus a version stamp that names the exact parquet it was built from, so a reader
can tell whether its copy is current by comparing one sha256.

  python3 stations_index.py --parquet stations.parquet --out stations.json [--built-on 2026-12-05]

The output is deterministic for a given parquet and --built-on date. Tests: test_stations_index.py
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
from pathlib import Path

FORMAT = "nthh.snotel-stations/1"
# Same populations as refresh.py (NETWORKS, ACTIVE_END_DATE); repeated here so this file
# imports nothing heavy and a reader of the index sees the rule beside the code that applies it.
NETWORKS = ("SNTL", "SNTLT", "SCAN")
ACTIVE_END_DATE_PREFIX = "2100"
COLUMNS = ["station_triplet", "name", "state", "network", "latitude", "longitude", "elevation_ft", "county", "end_date"]
ATTRIBUTION = "USDA NRCS National Water and Climate Center, AWDB station metadata, via source.coop/nthh/snotel"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_index(parquet: Path, built_on: datetime.date) -> dict:
    import pyarrow.parquet as pq

    data = parquet.read_bytes()
    table = pq.read_table(parquet, columns=COLUMNS)
    stations = []
    for r in table.to_pylist():
        if r["network"] not in NETWORKS or not str(r["end_date"] or "").startswith(ACTIVE_END_DATE_PREFIX):
            continue
        if r["name"] is None or r["latitude"] is None or r["longitude"] is None:
            continue  # cannot be listed or placed
        stations.append({
            "id": r["station_triplet"],
            "name": r["name"].strip(),
            "network": r["network"],
            "state": r["state"],
            "lngLat": [round(r["longitude"], 5), round(r["latitude"], 5)],
            "elevationFt": None if r["elevation_ft"] is None else round(r["elevation_ft"]),
            "county": r["county"] or None,
        })
    stations.sort(key=lambda s: s["id"])
    return {
        "format": FORMAT,
        "version": {
            "source": "stations.parquet",
            "sha256": sha256_bytes(data),
            "bytes": len(data),
            "rows": table.num_rows,
            "built_on": built_on.isoformat(),
        },
        "select": {"networks": list(NETWORKS), "active_end_date_prefix": ACTIVE_END_DATE_PREFIX},
        "attribution": ATTRIBUTION,
        "count": len(stations),
        "stations": stations,
    }


def dumps(index: dict) -> str:
    return json.dumps(index, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n"


def write_index(parquet: Path, out: Path, built_on: datetime.date | None = None) -> dict:
    built_on = built_on or datetime.datetime.now(datetime.timezone.utc).date()
    index = build_index(parquet, built_on)
    out.write_text(dumps(index), encoding="utf-8")
    return index


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--parquet", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--built-on", type=datetime.date.fromisoformat)
    args = ap.parse_args()
    index = write_index(args.parquet, args.out, args.built_on)
    print(f"wrote {args.out} ({args.out.stat().st_size:,} bytes, {index['count']} stations, parquet sha256 {index['version']['sha256']})")


if __name__ == "__main__":
    main()
