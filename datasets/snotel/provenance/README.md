# Pinned Folia files of the SNOTEL product

The SNOTEL product is built and refreshed by code in the Folia repository, in
`commons/publish/snotel-parquet` and `registry/recipes/snotel-refresh`. `index.json` binds each of
those files, at Folia commit `cd9d3f633fc20b94acc68bc21090e800669390b6` (branch `snotel-index`, recorded before it landed on Folia's
main), to its exact bytes in `blobs/<sha256>`, so the build can be checked when that commit is not
reachable. `export.py` wrote them from Git; `scripts/check_provenance.py` verifies them.

The station table and index scripts are also copied into [the dataset folder](../README.md) and run
from there. The daily archive, refresh and normals scripts are kept here only as pinned bytes; they
read the Folia registry recipe and have not been run from this repository.
