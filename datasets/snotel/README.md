# SNOTEL and SCAN station archive (USDA NRCS)

The snow and soil-climate stations of the USDA Natural Resources Conservation Service (NRCS), read
from its Air and Water Database (AWDB) REST API and served as Parquet at
[source.coop/nthh/snotel](https://source.coop/nthh/snotel). The product covers SNOTEL snow
telemetry (`SNTL`), SNOWLITE (`SNTLT`) and the Soil Climate Analysis Network (`SCAN`), plus the
manual snow courses (`SNOW`) in the station table.

**Status (2026-12-05):** hosted on Source Cooperative and recorded here from the hosted files. It is
not in the generated STAC catalog (see [Status in the catalog](#status-in-the-catalog)). Nothing was
rebuilt or uploaded for this record.

## What is hosted

Read anonymously on 2026-12-05 from `https://data.source.coop/nthh/snotel/`:

| File | Rows | What a row is |
| --- | ---: | --- |
| `stations.parquet` | 3,929 | A station: triplet, state, network, name, latitude, longitude, elevation (ft), begin and end dates, county, HUC, time zone, WKB point and `bbox` |
| `daily/archive.parquet` | 139,808,236 | One daily value of one element at one station, 1963-09-30 to 2025-09-30 (the last completed water year) |
| `daily/current.parquet` | 5,205,159 | The same, for the current water year as last built: 2025-10-01 to 2026-08-31 |
| `latest.parquet` | 16,849 | The newest reading of a station, element and depth |
| `station_elements.parquet` | 211,924 | A sensor a station has: element, duration, depth, period of record |
| `normals/daily_normals.parquet` | 553,557 | A 1991-2020 day-of-year normal |
| `normals/swe_timing.parquet` | 2,232 | A station's median snowpack peak, onset and melt-out |

Stations by network: 932 `SNTL`, 230 `SCAN`, 59 `SNTLT` and 2,708 `SNOW`, in 45 state codes. Of
these, 1,186 are marked active (917 `SNTL`, 211 `SCAN`, 58 `SNTLT`); a station is active when its
`end_date` begins `2100`, the value AWDB uses for "still reporting". `huc` is null for 65 stations
and `timezone` for the 2,708 snow courses.

The daily files share one long schema and hold 13 elements: `WTEQ` (snow water equivalent), `SNWD`
(snow depth), `SNDN`, `SNRR`, `PREC`, `PRCP`, `PRCPSA`, `TOBS`, `TMAX`, `TMIN`, `TAVG`, `SMS` and
`STO`. Where NRCS revised a reading, the file carries the current value and the original. The
hosted [product README](https://data.source.coop/nthh/snotel/README.md) lists the columns and
example queries.

`stations.parquet` is GeoParquet 1.1 with a WKB point column, a `bbox` covering column and the
dataset extent `[-165.12042, 17.71833, -64.75, 70.28062]`, in longitude and latitude with no CRS
written, which readers take as OGC:CRS84.

## Station index

`stations.json` is a small list of the 1,186 active stations (`SNTL`, `SNTLT`, `SCAN`) with name,
position, elevation and county, for an app that must list stations without reading a Parquet file.
Its `version.sha256` names the exact `stations.parquet` it was made from, so a reader compares one
hash to see whether its copy is current.

**It is not hosted yet.** On 2026-12-05 `https://data.source.coop/nthh/snotel/stations.json`
answered 404. It is published with the next refresh. The draft made from the hosted
`stations.parquet` (`sha256 52a9a3a1...2311b`) is reproduced below.

## Repeat locally

The station table and the index scripts run from this folder:

```sh
cd datasets/snotel
uv sync --locked
uv run --locked python -m unittest test_stations_index -v
uv run --locked python fetch_stations.py --out ../../.local/snotel/stations-new
uv run --locked python stations_index.py --parquet ../../.local/snotel/stations-new/stations.parquet --out ../../.local/snotel/stations-new/stations.json
```

`fetch_stations.py` makes one anonymous request for the whole AWDB station table, keeps the four
networks client-side (the API ignores a network filter), and writes `stations.parquet` and
`stations.json`. A new fetch will not equal the hosted file: the table changes as NRCS adds and
retires stations. Use a fresh output directory.

Checked on 2026-12-05: running `stations_index.py` on the hosted `stations.parquet` gave a
`stations.json` byte for byte equal to the draft (1,186 stations, 169,053 bytes, `--built-on
2026-12-05`).

The daily archive, its refresh, the sensor inventory and the normals are built by Folia's
`commons/publish/snotel-parquet` and `registry/recipes/snotel-refresh`. Their exact bytes at Folia
commit `cd9d3f633fc20b94acc68bc21090e800669390b6` are in [provenance/](provenance/README.md). They
were not run from this repository.

## Refresh

`refresh.py` is written to rebuild the current water year every day: it re-reads a trailing 90-day
window from AWDB (NRCS revises history), merges it with the older rows of `daily/current.parquet`,
rewrites that file and `latest.parquet`, and does nothing when the work is already done. The archive
file is meant to be rewritten only quarterly. This is the design in the code. On 2026-12-05 the
hosted daily files still ended on 2026-08-31 and every hosted file was last modified 2026-09-02, so
no refresh has run since then.

## Source and licence

USDA NRCS National Water and Climate Center, Air and Water Database (AWDB) REST API,
`https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1`. These are US Government works in the public
domain, as the producer code records ([government works](https://www.usa.gov/government-works));
cite NRCS as the source. NRCS pages could not be read by an automated client on 2026-12-05, so no
NRCS attribution policy is quoted. The scripts are Apache-2.0. These files are a format conversion,
not an NRCS product.

## Status in the catalog

The generated STAC catalog lists a dataset only when it has an immutable release package, a
checksum-bound manifest and a hosting report (see [catalog-workflow](../../docs/catalog-workflow.md)).
This product is rewritten in place by its refresh and has none of these, so the record's
`publication.status` is `hosted_live_refreshed`, not `published`, and no collection is generated.
Giving it one needs a decision on how a refreshed product is versioned.
