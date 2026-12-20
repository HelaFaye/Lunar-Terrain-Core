#!/usr/bin/env python3
"""Deterministic per-window comparison of SLDEM2015 128-ppd source products."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import sys

SCHEMA_VERSION = 1
ALGORITHM_VERSION = "overview-compare-v1"
WINDOW_SIZE = 16
NODATA = -32768
EXPECTED_GRID = (46080, 15360)
SITES = {
    "equator_0E": (0.0, 0.0),
    "north_30_45E": (30.0, 45.0),
    "south_30_90W": (-30.0, -90.0),
    "north_55_120E": (55.0, 120.0),
    "south_55_170E": (-55.0, 170.0),
}


def fingerprint(source_128_sha256: str, source_512_sha256: str) -> str:
    payload = {
        "algorithm": ALGORITHM_VERSION,
        "grid": "SLDEM2015-128ppd-DE421-ME",
        "overview": "512ppd-internal-overview-index-1",
        "window_size": WINDOW_SIZE,
        "scale_m_per_raw_unit": 0.5,
        "nodata": NODATA,
        "source_128_sha256": source_128_sha256,
        "source_512_sha256": source_512_sha256,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def compare_window(site: str, coarse_path: str, fine_path: str,
                   source_128_sha256: str, source_512_sha256: str) -> dict:
    if site not in SITES:
        raise ValueError(f"Unknown site: {site}")
    if len(source_128_sha256) != 64 or len(source_512_sha256) != 64:
        raise ValueError("Both verified source SHA-256 values are required")

    import numpy as np
    from osgeo import gdal

    gdal.UseExceptions()
    gdal.SetConfigOption("GDAL_CACHEMAX", "256")
    coarse_ds = gdal.OpenEx(coarse_path, gdal.OF_RASTER,
                            allowed_drivers=["JP2OpenJPEG"])
    fine_ds = gdal.OpenEx(fine_path, gdal.OF_RASTER,
                          allowed_drivers=["JP2OpenJPEG"])
    if coarse_ds is None or fine_ds is None:
        raise RuntimeError("Could not open both JP2 datasets with JP2OpenJPEG")
    coarse_band = coarse_ds.GetRasterBand(1)
    fine_overview = fine_ds.GetRasterBand(1).GetOverview(1)
    if fine_overview is None:
        raise RuntimeError("512-ppd JP2 lacks the expected 128-ppd internal overview")
    if (coarse_ds.RasterXSize, coarse_ds.RasterYSize) != EXPECTED_GRID:
        raise RuntimeError("128-ppd source dimensions differ from expected grid")
    if (fine_overview.XSize, fine_overview.YSize) != EXPECTED_GRID:
        raise RuntimeError("512-ppd 128-ppd overview dimensions differ from coarse grid")
    if coarse_band.DataType != gdal.GDT_Int16 or fine_overview.DataType != gdal.GDT_Int16:
        raise RuntimeError("Expected raw Int16 samples from both datasets")

    lat, lon = SITES[site]
    line = math.floor(1 + 7679.5 - lat * 128 + 0.5)
    sample = math.floor(1 + 23039.5 + lon * 128 + 0.5)
    x, y = sample - 1 - WINDOW_SIZE // 2, line - 1 - WINDOW_SIZE // 2
    if x < 0 or y < 0 or x + WINDOW_SIZE > EXPECTED_GRID[0] or y + WINDOW_SIZE > EXPECTED_GRID[1]:
        raise RuntimeError(f"{site}: comparison window outside 128-ppd raster")

    def read(band, label):
        values = band.ReadAsArray(x, y, WINDOW_SIZE, WINDOW_SIZE)
        if values is None or values.shape != (WINDOW_SIZE, WINDOW_SIZE):
            raise RuntimeError(f"{label}: incorrect window shape")
        if values.dtype != np.int16 or not np.isfinite(values).all():
            raise RuntimeError(f"{label}: expected finite raw Int16 samples")
        return values

    coarse = read(coarse_band, "128-ppd source")
    overview = read(fine_overview, "512-ppd internal overview")
    valid = (coarse != NODATA) & (overview != NODATA)
    count = int(valid.sum())
    if count == 0:
        raise RuntimeError(f"{site}: no overlapping valid samples")
    delta = (coarse[valid].astype(np.float64) - overview[valid].astype(np.float64)) * 0.5
    absolute = np.abs(delta)
    return {
        "schema_version": SCHEMA_VERSION,
        "algorithm_version": ALGORITHM_VERSION,
        "fingerprint": fingerprint(source_128_sha256, source_512_sha256),
        "site": site,
        "window": {"x": x, "y": y, "width": WINDOW_SIZE, "height": WINDOW_SIZE},
        "valid": count,
        "coarse_no_data": int((coarse == NODATA).sum()),
        "overview_no_data": int((overview == NODATA).sum()),
        "bias_m": float(delta.mean()),
        "mae_m": float(absolute.mean()),
        "rmse_m": float(np.sqrt(np.mean(delta * delta))),
        "p95_abs_m": float(np.percentile(absolute, 95, method="higher")),
        "max_abs_m": float(absolute.max()),
    }


def aggregate_results(paths: list[Path]) -> list[dict]:
    rows = []
    for path in paths:
        with path.open(encoding="utf-8") as stream:
            item = json.load(stream)
        if item.get("schema_version") != SCHEMA_VERSION:
            raise ValueError(f"{path}: unsupported result schema")
        if item.get("algorithm_version") != ALGORITHM_VERSION:
            raise ValueError(f"{path}: algorithm version mismatch")
        rows.append(item)
    names = [row.get("site") for row in rows]
    if len(rows) != len(SITES) or set(names) != set(SITES) or len(set(names)) != len(names):
        raise ValueError("Expected exactly one result for each of the five configured sites")
    fingerprints = {row.get("fingerprint") for row in rows}
    if len(fingerprints) != 1 or None in fingerprints:
        raise ValueError("Window results have missing or inconsistent source fingerprints")
    numeric = ("bias_m", "mae_m", "rmse_m", "p95_abs_m", "max_abs_m")
    for row in rows:
        if not isinstance(row.get("valid"), int) or row["valid"] < 1:
            raise ValueError(f"{row['site']}: invalid paired sample count")
        for key in numeric:
            value = row.get(key)
            if not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f"{row['site']}: invalid metric {key}")
    return sorted(rows, key=lambda row: list(SITES).index(row["site"]))


def write_summary(rows: list[dict], path: Path) -> None:
    lines = [
        "# SLDEM2015 bounded overview comparison",
        "",
        "Official 128-ppd source versus the 128-ppd internal overview in the 512-ppd JP2. This is not a native 512-ppd comparison, a 4×4 footprint statistic, a registration residual, or terrain-accuracy validation.",
        "",
        "| Window | Valid | Bias (m) | MAE (m) | RMSE (m) | P95 abs (m) | Max abs (m) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['site']} | {row['valid']} | {row['bias_m']:.3f} | "
            f"{row['mae_m']:.3f} | {row['rmse_m']:.3f} | "
            f"{row['p95_abs_m']:.3f} | {row['max_abs_m']:.3f} |"
        )
    lines += ["", f"Common source fingerprint: `{rows[0]['fingerprint']}`", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    window = sub.add_parser("window")
    window.add_argument("--site", required=True, choices=SITES)
    window.add_argument("--coarse", required=True)
    window.add_argument("--fine", required=True)
    window.add_argument("--source-128-sha256", required=True)
    window.add_argument("--source-512-sha256", required=True)
    window.add_argument("--output", required=True)
    aggregate = sub.add_parser("aggregate")
    aggregate.add_argument("--results-dir", required=True)
    aggregate.add_argument("--summary", required=True)
    args = parser.parse_args()
    if args.command == "window":
        result = compare_window(args.site, args.coarse, args.fine,
                                args.source_128_sha256, args.source_512_sha256)
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_suffix(destination.suffix + ".part")
        temporary.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n",
                             encoding="utf-8")
        json.loads(temporary.read_text(encoding="utf-8"))
        temporary.replace(destination)
        print(json.dumps(result, sort_keys=True), flush=True)
    else:
        paths = sorted(Path(args.results_dir).glob("*.json"))
        rows = aggregate_results(paths)
        write_summary(rows, Path(args.summary))
        print(f"Validated {len(rows)} window results with one source fingerprint.")
        print(Path(args.summary).read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
