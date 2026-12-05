#!/usr/bin/env python3
"""Keep the exact bytes of the Folia files that build and refresh the SNOTEL product.

    python3 datasets/snotel/provenance/export.py --folia PATH_TO_FOLIA_CHECKOUT --revision COMMIT

The producer code lives in Folia's commons/publish/snotel-parquet and registry/recipes/snotel-refresh.
Each file is read from the Git commit given, copied to blobs/<sha256>, and bound in index.json by
path, commit, size and hash, so the build can be checked when that commit is no longer reachable.
scripts/check_provenance.py verifies the result.
"""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = [
    "commons/publish/snotel-parquet/README.md",
    "commons/publish/snotel-parquet/fetch_stations.py",
    "commons/publish/snotel-parquet/stations_index.py",
    "commons/publish/snotel-parquet/test_stations_index.py",
    "commons/publish/snotel-parquet/fetch_station_elements.py",
    "commons/publish/snotel-parquet/fetch_normals.py",
    "commons/publish/snotel-parquet/backfill.py",
    "commons/publish/snotel-parquet/repack_inputs.py",
    "commons/publish/snotel-parquet/repack.py",
    "commons/publish/snotel-parquet/refresh.py",
    "registry/recipes/snotel-refresh/README.md",
    "registry/recipes/snotel-refresh/folia.yaml",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folia", required=True, type=Path)
    ap.add_argument("--revision", required=True)
    args = ap.parse_args()
    (HERE / "blobs").mkdir(exist_ok=True)
    files = []
    for path in FILES:
        raw = subprocess.run(["git", "show", f"{args.revision}:{path}"], cwd=args.folia,
                             capture_output=True, check=True).stdout
        digest = hashlib.sha256(raw).hexdigest()
        (HERE / "blobs" / digest).write_bytes(raw)
        files.append({"path": path, "git_revision": args.revision, "bytes": len(raw),
                      "sha256": digest, "blob": f"blobs/{digest}"})
    index = {"schema_version": 1,
             "purpose": "Exact bytes of the Folia files that build and refresh the SNOTEL product; paths are in the Folia repository at the named revision.",
             "files": files}
    (HERE / "index.json").write_text(json.dumps(index, indent=1) + "\n")
    print(len(files), "files,", len({f["sha256"] for f in files}), "blobs")


if __name__ == "__main__":
    main()
