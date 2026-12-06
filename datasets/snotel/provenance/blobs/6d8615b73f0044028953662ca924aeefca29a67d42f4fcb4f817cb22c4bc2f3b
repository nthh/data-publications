#!/usr/bin/env python3
"""Fetch the AWDB station table and write stations.parquet (geometry as WKB).

Anonymous public API; one call. The networkCds filter is applied CLIENT-side —
probed 2026-08-31: the /stations endpoint returns all 7,142 stations regardless
of the parameter, so filtering here is the contract, not an optimization.
"""
from __future__ import annotations

import argparse
import json
import struct
import urllib.request
from pathlib import Path

AWDB = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1"
V0_NETWORKS = ("SNTL", "SNTLT", "SCAN", "SNOW")


def point_wkb(lon: float, lat: float) -> bytes:
    # Little-endian WKB Point: byteOrder=1, type=1, x, y.
    return struct.pack("<BIdd", 1, 1, lon, lat)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--networks", default=",".join(V0_NETWORKS))
    args = ap.parse_args()
    networks = {n.strip() for n in args.networks.split(",") if n.strip()}

    import pyarrow as pa
    import pyarrow.parquet as pq

    with urllib.request.urlopen(f"{AWDB}/stations?activeOnly=false", timeout=120) as r:
        stations = json.load(r)
    rows = [s for s in stations if s.get("networkCode") in networks]
    rows.sort(key=lambda s: s["stationTriplet"])
    print(f"{len(stations)} stations from AWDB; keeping {len(rows)} in {sorted(networks)}")

    def col(k, default=None):
        return [s.get(k, default) for s in rows]

    # Cookbook conformance (geomermaids.com/cookbook/geoparquet, audited 2026-08-31):
    # bbox-min spatial sort, a 1.1 `covering` bbox struct column, dataset bbox in the geo
    # metadata, and CRS omitted so readers assume OGC:CRS84 (the data IS lon/lat WGS84) —
    # an explicit null was our first draft and is nonstandard.
    rows.sort(key=lambda s: (s.get("longitude") or 0.0, s.get("latitude") or 0.0))
    table = pa.table(
        {
            "station_triplet": pa.array(col("stationTriplet"), pa.string()),
            "station_id": pa.array([t.split(":")[0] for t in col("stationTriplet")], pa.string()),
            "state": pa.array([t.split(":")[1] for t in col("stationTriplet")], pa.string()),
            "network": pa.array(col("networkCode"), pa.string()),
            "name": pa.array(col("name"), pa.string()),
            "latitude": pa.array(col("latitude"), pa.float64()),
            "longitude": pa.array(col("longitude"), pa.float64()),
            "elevation_ft": pa.array(col("elevation"), pa.float64()),
            "begin_date": pa.array(col("beginDate"), pa.string()),
            "end_date": pa.array(col("endDate"), pa.string()),
            "county": pa.array(col("countyName"), pa.string()),
            "huc": pa.array([str(h) if h is not None else None for h in col("huc")], pa.string()),
            "timezone": pa.array([str(t) if t is not None else None for t in col("dataTimeZone")], pa.string()),
            "geometry": pa.array(
                [point_wkb(s["longitude"], s["latitude"]) if s.get("longitude") is not None else None for s in rows],
                pa.binary(),
            ),
            "bbox": pa.array(
                [
                    {"xmin": s["longitude"], "ymin": s["latitude"],
                     "xmax": s["longitude"], "ymax": s["latitude"]}
                    if s.get("longitude") is not None else None
                    for s in rows
                ],
                pa.struct([("xmin", pa.float64()), ("ymin", pa.float64()),
                           ("xmax", pa.float64()), ("ymax", pa.float64())]),
            ),
        }
    )
    lons = [s["longitude"] for s in rows if s.get("longitude") is not None]
    lats = [s["latitude"] for s in rows if s.get("latitude") is not None]
    geo_meta = {
        "version": "1.1.0",
        "primary_column": "geometry",
        "columns": {
            "geometry": {
                "encoding": "WKB",
                "geometry_types": ["Point"],
                "bbox": [min(lons), min(lats), max(lons), max(lats)],
                "covering": {"bbox": {"xmin": ["bbox", "xmin"], "ymin": ["bbox", "ymin"],
                                       "xmax": ["bbox", "xmax"], "ymax": ["bbox", "ymax"]}},
            }
        },
    }
    table = table.replace_schema_metadata({b"geo": json.dumps(geo_meta).encode()})
    out = Path(args.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    path = out / "stations.parquet"
    pq.write_table(table, path, compression="zstd")
    print(f"wrote {path} ({path.stat().st_size:,} bytes, {table.num_rows} rows)")

    # The small index of the stations that report now, stamped with this parquet's sha256.
    from stations_index import write_index

    index = write_index(path, out / "stations.json")
    print(f"wrote {out / 'stations.json'} ({index['count']} stations, parquet sha256 {index['version']['sha256']})")


if __name__ == "__main__":
    main()
