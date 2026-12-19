# SPICE kernel setup

**Status:** candidate reproducible kernel set; binary files have not been downloaded, locally hashed, or exercised here.

## Frame realization

The inspected SLDEM2015 PDS3 label declares **MEAN EARTH/POLAR AXIS OF DE421**, east-positive longitude, bounds −180° to +180°, and a spherical 1,737.4 km reference radius. Latitude type is not stated.

The adapter defaults to Earth frame `ITRF93` and lunar frame `MOON_ME`. NAIF's DE440 frame kernel documents `MOON_ME` as closely aligned with DE421 ME, with a maximum difference of approximately 1 m over 1900–2051. Carry this term in downstream uncertainty budgets. Do not substitute `IAU_MOON` or `MOON_PA`.

## Candidate kernel set

Load in this order and preserve exact bytes and SHA-256 hashes:

| Order | Kernel | Role | Official source |
|---:|---|---|---|
| 1 | `naif0012.tls` | Leap seconds; UTC to ET | [NAIF LSK](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/lsk/naif0012.tls) |
| 2 | `pck00011.tpc` | Generic body constants | [NAIF PCK](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/pck00011.tpc) |
| 3 | `de440s.bsp` | Sun, Earth, Moon ephemerides | [NAIF SPK](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp) |
| 4 | `earth_620120_260806.bpc` | Earth orientation in ITRF93 | [NAIF PCK](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/earth_620120_260806.bpc) |
| 5 | `moon_pa_de440_200625.bpc` | DE440 lunar orientation | [NAIF PCK](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/moon_pa_de440_200625.bpc) |
| 6 | `moon_de440_250416.tf` | Lunar frames and `MOON_ME` alias | [NAIF FK](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/fk/satellites/moon_de440_250416.tf) |

Verify time coverage for every requested epoch; this list is a candidate, not a guarantee of coverage.

## Reproducibility

Record retrieval date, byte length, SHA-256, source URL, toolkit and SpiceyPy versions, kernel load order, aberration correction, frames, UTC/ET, and successful frame/time coverage checks. Cross-check a result independently. Keep binary kernels in a local data cache, not Git.

The adapter uses geometric `NONE` aberration correction. Apparent-place and light-time corrections are separate work.
