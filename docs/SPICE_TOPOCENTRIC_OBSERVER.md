# SPICE topocentric observer adapter

**Status:** implemented with synthetic fake-SPICE tests; no real kernel set has been run.

Compute a terrestrial observer's position relative to the Moon from a timezone-aware epoch, WGS84 geodetic site, explicit local kernels, and named Earth/lunar frames.

Implementation: `lunar_terrain_core/spice_geometry.py`; optional runtime SpiceyPy 8.4.0.

## Computation

1. Normalize the epoch to UTC and convert to SPICE ET.
2. Convert the WGS84 site to Earth-fixed Cartesian coordinates.
3. Transform the site vector to J2000.
4. Add it to Earth's geometric state relative to the Moon.
5. Transform the Moon-relative observer vector into the requested lunar body-fixed frame.
6. Compute sub-observer coordinates from the Moon reference spheroid.
7. Compute geometric local ENU altitude/azimuth.
8. Compute phase angle and idealized illuminated fraction.
9. Record toolkit version, ordered kernel filenames, individual SHA-256 hashes, and canonical manifest hash.

State vectors use geometric `NONE` aberration correction.

## Output

- Observer vector/range: km, Moon-centred, selected lunar frame.
- Sub-observer latitude: planetographic degrees.
- Longitude: east-positive degrees in [−180°, 180°).
- Site azimuth: north-through-east degrees in [0°, 360°).
- Site altitude: geometric, without refraction.
- Illuminated fraction: idealized `(1 + cos(phase))/2`, not a photometric model.

## Kernel handling

Explicit local kernel paths are required. Load order is preserved; hashes are recorded; only kernels loaded by this call are unloaded in reverse order. Existing SPICE kernel-pool contents are not cleared. See [kernel setup](SPICE_KERNELS.md).

## Limits

This module does not estimate camera attitude, focal length, distortion, exposure time, or site coordinates; apply refraction/horizon obstruction; map pixels to lunar coordinates; fit image landmarks; or intersect rays with a DEM. Observer position is not a camera optical-centre pose.
