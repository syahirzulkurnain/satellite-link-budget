# P08 — Local Python-backed engineering lab (V0.4.0)

## Run locally

From the repository root, activate the existing virtual environment if needed:
```powershell
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
python app.py
```
Open http://127.0.0.1:8000 in Edge or Chrome. Keep the server terminal open; Ctrl+C stops it.
If the port is occupied, run `python app.py --port 8001` and open http://127.0.0.1:8001.
No additional packages are needed for the app. Do not open web/index.html as a file.
The original approved UX prototype is unchanged.

## Architecture

The web UI sends JSON inputs over loopback to app.py. src/application.py adapts them to
the existing SI calculation engine (src/extended.py, src/orbit.py, src/geometry.py).
The five link modes, geometry and orbital element calculation use Python results.
The orbital canvas projects Python-generated ECI points and displays six construction stages;
the vector orientation is illustrative, not time propagation. Comparison and dashboards
reuse the same Python results; the static practice question is checked in the browser.
Inputs are kept in memory for this session only; refresh restores synthetic defaults.
The local UI uses synchronous loopback requests with a small result cache; this is a
local development preview, not a production web server.

API routes:
- GET / and /api/health
- POST /api/link (mode + inputs)
- POST /api/geometry
- POST /api/orbit

The server binds only to 127.0.0.1; it checks request Host and Origin, limits request size,
and does not serve arbitrary files. Do not expose this development server to a network.

## Acceptance
- 74 automated Python tests (59 existing, 15 new application/HTTP checks).
- JavaScript syntax and simulated DOM smoke checks on all navigation screens and 25 link stages.
- Windows browser acceptance still required: all labs load, changing inputs updates outputs,
  invalid input shows an error, orbital sliders and construction stages render,
  comparison and dashboard display the expected results.
- Existing Excel validation: 177 selected cached cells matched in legacy compatibility mode.
  The UI uses SI constants and consistent reference planes instead; slight differences
  are expected. Synthetic UI inputs need not match the workbook cases.

Training only: simplified link assumptions; no rain availability model, coverage contour
interpolation, interference certification, real orbit propagation or operational assurance.
Do not include actual private workbook data, sensitive satellite parameters, or locations
in public GitHub commits.
