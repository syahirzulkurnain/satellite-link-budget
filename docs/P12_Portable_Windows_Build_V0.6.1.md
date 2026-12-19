# P12 — Portable Windows packaging (development preview)

## Objective

Build a self-contained one-folder Windows distribution for controlled offline
acceptance. The recipient extracts the entire archive and double-clicks
SatLinkLab.exe; the packaged launcher starts a loopback-only server and
opens the default browser. Closing the console or Ctrl+C stops the local
server. No Python or pip installation at recipient runtime.

The ordinary source mode (python app.py), application version V0.6.1 and
engineering engine remain unchanged. This is not the public V1.0 release.

## Developer steps

Extract the P12 patch directly into the repository root. Open the existing
PowerShell terminal with the Python virtual environment activated.

1. Check the actual interpreter target:
   `python -c "import sysconfig; print(sysconfig.get_platform())"`
   Expected win-amd64 (x64) or win-arm64. The package target follows Python,
   not just the physical processor. Build separately using the intended target
   interpreter and test the recipient's architecture. Do not rename an ARM64
   package as x64 or vice versa.
2. Run `python -m unittest discover -s tests -v` (expected 125 tests after P12.1).
3. Run `python launcher.py --self-test` (expected JSON PASS).
4. Install pinned build dependency in the developer virtual environment:
   `python -m pip install --only-binary=:all: -r packaging/requirements-build.txt`
   Internet is required here, not on recipient machines.
5. Stop any running app.py. Run `python packaging/build_windows.py`.
   The script builds a temporary one-folder distribution, checks the executable
   architecture, starts the packaged binary in self-test mode, checks the
   archive, and writes its SHA-256 checksum. It fails rather than silently
   overwriting a previous archive. Choose a new --output-dir for another build.
6. Find the generated ZIP and .sha256 in the sibling SatLinkLab-Releases
   directory (outside the Git repository). Do not commit build binaries.
7. Extract the ZIP to a separate folder (e.g. Desktop/SatLink Test) and
   double-click SatLinkLab.exe. Do not move it away from _internal.
   Confirm branding, at least one orbital lab, one link lab, comparison,
   calculator and formula reference, and close/relaunch.

The self-test does not open a browser; it validates the real server's health
version, HTML, three branding assets and all 29 calculator default calls
from the built executable. It is not a replacement for Windows browser UAT.

## Distribution boundary

The packaging command adds only the web UI and the three required branding
assets. The executable icon is linked by the builder. The output ZIP contains
only the generated application directory, quickstart, development guide,
build metadata and licence notices. It does not copy the repository, course
slides, workbook, tests, Git history or development environment as a whole.
Review the actual packaged files and bundled dependency notices before public
release. MIT remains a candidate for the original source.
The archive is intentionally named Preview and has not been code-signed.
If endpoint policy blocks execution, follow authorised procedures; do not
disable security controls.

Official builder documentation:
- https://pyinstaller.org/en/stable/usage.html
- https://pyinstaller.org/en/stable/runtime-information.html
- https://pyinstaller.org/en/stable/license.html
- https://pypi.org/project/pyinstaller/6.22.3/

## Status

125 tests passed in the build environment (including seven launcher tests).
The P12.1 patch handles WinError 10013 and 10048 on the first nonzero local port;
it retries on an OS-selected port once and propagates all other failures.
Windows rerun after this patch is pending.
The source launcher self-test passed all 29 calculator calls and three assets.
Windows-specific executable creation and offline clean-PC acceptance remain
pending. A Linux-generated executable would not satisfy the Windows target;
the build must be run using the appropriate Windows interpreter.
