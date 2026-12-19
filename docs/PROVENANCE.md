# Provenance and third-party notices

## Project source

The Python modules in this repository are project-owned implementation code maintained by HelaFaye and are distributed under Apache-2.0. Copyright: 2026 HelaFaye. No AI authorship or collaborator attribution is asserted.

## Scientific data contracts

The SLDEM2015 grid dimensions, projection offsets, coordinate-system declaration, longitude direction/range, latitude coverage, reference radius, and scale/offset are transcribed from the cited [SLDEM2015 PDS3 product label](https://imbrium.mit.edu/DATA/SLDEM2015/GLOBAL/JP2/SLDEM2015_512_60S_60N_000_360_JP2.LBL). No raster pixels or derived terrain data are included.

SPICE kernel names, frame definitions, and frame-alignment notes are based on the official [NAIF generic kernel archive](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/) and [NAIF documentation](https://naif.jpl.nasa.gov/naif/documentation.html). The candidate kernels are not redistributed.

## Third-party software

SpiceyPy is an optional runtime dependency pinned in `requirements-spice.txt`; it is not vendored. Its own license and notices apply to that dependency. Python's standard library is used for the core test suite.

GitHub Actions are referenced by immutable commit SHA in the workflow. Their code is not copied into this repository.

## Explicit exclusions

This repository contains no third-party photographs, image derivatives, private observation records, product or manufacturing specifications, raw DEM files, binary SPICE kernels, credentials, or private project documentation. Synthetic tests use generated values only.

## Review rule

Any future external code, data, or documentation excerpt must receive a separate source, license, attribution, and compatibility review before inclusion. A URL or factual parameter reference does not imply that the referenced dataset or software is redistributed here.
