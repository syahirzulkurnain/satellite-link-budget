![SatLink Lab — Satellite Communications Engineering Laboratory](assets/branding/github-banner.png)

# SatLink Lab

**Satellite Communications Engineering Laboratory**  
*From Orbital Mechanics to End-to-End Link Performance*

Developed by **Muhammad Syahir Zulkurnain**.

SatLink Lab is an offline, interactive engineering training application derived from
the developer's satellite link budget learning workbook. It helps learners
understand intermediate calculations, units, and the relationship between
orbital geometry, RF systems, modem parameters and end-to-end link performance.

**Development version: V0.6.1.** A portable Windows V1.0 release is planned
but not yet published.

## Capabilities

- Keplerian orbital elements with staged 3D construction and geometry visualisation.
- Satellite look angles, slant range, azimuth, elevation and visibility.
- Five link budget labs: SCPC forward, SCPC coverage inputs, multi-carrier
  forward, multi-carrier coverage inputs and multi-carrier return.
- Stage-by-stage equations, results, scenario comparison and engineering dashboards.
- 29 standalone engineering calculators with reusable Formula Reference.
- Local Python calculation engine; no cloud services required at runtime.

## Run from source (Windows)

Download or clone the repository into a folder. Python must already be
installed (Python 3.14.3 used in developer testing). Open PowerShell at
the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
python app.py
```

Open **http://127.0.0.1:8000** in Chrome or Edge. Keep the terminal running.
Press Ctrl+C in the terminal to stop. If PowerShell activation is restricted,
use `.\.venv\Scripts\python.exe app.py` instead. Runtime uses Python's
standard library; no separate package installation is needed.

Do not open `web/index.html` directly; the application needs its local engine.
You can specify an alternative local port with `python app.py --port 8001`.

## Documentation

- [User guide](docs/User_Guide.md) ([PDF](docs/SatLink_Lab_User_Guide_V0.6.1.pdf))
- [Technical overview](docs/TECHNICAL_OVERVIEW.md)
- [Validation summary](docs/VALIDATION_SUMMARY.md)
- [Model boundaries](docs/KNOWN_LIMITATIONS.md)
- [Release checklist](docs/RELEASE_CHECKLIST.md)
- [Changelog](CHANGELOG.md)

## Validation and intended use

The engine has been tested against selected cached results from the developer's
original workbook, regression tests and synthetic examples. See the validation
summary for scope and evidence. It is not independently certified, and workbook
compatibility does not establish universal formula correctness.

This is an educational application, not a mission planning or operational
availability tool. Coverage, power and threshold inputs must be supplied on
consistent references; interference, availability and detailed payload behaviour
are outside the current model.

Private course documents, workbook data and real-world operational information
are not part of the public release. Any course-material attribution should be
accurate and must not imply institutional endorsement.

## Licensing

MIT is under consideration. The final licence and permissions for any distributed
materials will be confirmed before public release.
