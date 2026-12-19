# P11 — Final testing and documentation (development V0.6.1)

## Install

Stop the running server with Ctrl+C. Extract this patch directly into the
existing satellite-link-budget repository root. Replace the updated
code/test files and the updated calculator test; retain existing assets and
other files. This is a patch, not a standalone application.

The release README and changelog are drafts under docs to avoid overwriting
existing repository files. After review, merge their contents into README.md
and CHANGELOG.md at the repository root; the README draft's links and
banner path are intended for the repository root.

## Local test

```powershell
python -m unittest discover -s tests -v
python app.py
```

Expected: 118 tests pass and SatLink Lab V0.6.1 starts.
Open http://127.0.0.1:8000 and refresh.

### Targeted browser recheck

In Engineering Calculator:
1. Additional propagation losses: enter a negative atmospheric loss, then
   negative rain, polarisation and pointing values separately. Verify names.
2. Occupied bandwidth: zero symbol rate names MBaud; allocated bandwidth:
   zero occupied bandwidth names MHz.
3. Power conversion, saturated power, and G/T: zero power/temperature should
   name the relevant field, not a generic linear ratio.
4. Geometry calculator: latitude 91, station longitude 181, satellite
   longitude 181 and altitude 0 rejected with field-specific messages.
   Restore example and inspect signed squared terms in elevation.
5. Inspect symbol-rate and satellite-radius notation and C/N0 constant note.
6. Approximate HPBW: default ~1.49 degrees, not excessive precision.
7. Open Formula Reference, a link budget and About; verify no regression.

Reset examples after testing. The 29 default calculator result vectors
were exactly equal to V0.6.0 in build-environment testing.

Review developer guide and documentation; report any formula/content issue
before final release. This patch does not close scientific source reconciliation
or publish the repository. MIT is a candidate only; no licence is applied.
