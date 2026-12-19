# P14 — V1.0.0 release preparation

The owner confirmed the public-release objective and chose MIT for original
software. The owner confirmed no sensitive information and declined an
independent repository audit. Clean-PC acceptance is deferred with owner
acceptance of the working V0.6.1 preview. No new core calculation features.

Stop SatLink Lab, extract this patch directly to the repository root and replace
the files listed in the ZIP. It intentionally replaces the root README.md
and LICENSE (if previously present) with the final approved product identity
and chosen licence; check that any owner-specific changes are retained.

Rerun locally:

```powershell
python -m unittest discover -s tests -v
python launcher.py --self-test
python packaging/build_windows.py
```

Expected: 125 tests pass; self-test reports version 1.0.0 and 29 calculators;
build reports BUILD PASS. The ZIP and corresponding SHA-256 file are written to
the sibling SatLinkLab-Releases folder, with name SatLinkLab-V1.0.0-Windows-x64.zip
when using the previously confirmed win-amd64 interpreter.

Extract that exact new archive outside the repository and launch SatLinkLab.exe.
Confirm title, branding, About version, one orbital calculation, one link lab,
calculator and Formula Reference. Confirm no old preview ZIP is selected.
Only after successful testing, commit and push the source files and submit
the release build for owner approval. The binary and checksum are uploaded as
release assets separately, not committed into source.

Do not claim separate clean-PC or macOS testing passed. Do not publish private
course files or third-party materials without appropriate permission. MIT applies
to original software and original associated documentation, not other parties'
materials. No automated GitHub publishing or visibility change is performed.
