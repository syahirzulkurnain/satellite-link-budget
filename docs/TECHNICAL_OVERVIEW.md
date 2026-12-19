# Technical overview — V0.6.1

## Architecture

Browser UI (`web/index.html`, local HTML/CSS/JavaScript) → loopback JSON API
(`app.py`) → presentation adapter (`src/application.py`) or shared calculator
catalogue (`src/calculators.py`) → numerical Python modules (`src/`).
The frontend and branded assets are served locally. No remote service,
database or third-party runtime dependencies are required.

- `constants.py`, `units.py`: constants, finite input checks and conversions
- `antenna.py`, `transmitter.py`, `receiver.py`, `propagation.py`:
  RF and thermal-noise building blocks
- `geometry.py`, `orbit.py`: spherical-Earth look angles and bound two-body orbit
- `link.py`, `modem.py`, `scpc.py`, `extended.py`: link ratios,
  modem rates, single and multi-carrier calculations
- `application.py`: scenario mapping, visibility and capacity presentation gates
- `calculators.py`: 29 interactive calculations and one formula reference catalogue

## Local API

GET / serves the UI; GET /api/health reports product and version.
POST /api/link, /api/geometry, /api/orbit accept scenario inputs;
POST /api/calculators returns the catalogue; POST /api/calculator calculates
one selected formula. Branded images use an exact local allowlist. Server
binds to 127.0.0.1 only; it does not expose arbitrary repo files. This is
not designed or security-certified for hosting on a public or shared network.

## Calculation conventions

- SI-based operational training engine; explicit units on user fields.
- Workbook validators use legacy conventions to compare cached cells.
- G/T uses coherent antenna-input noise temperature and gain; legacy
  reference planes are separately documented rather than silently mixed.
- C/N depends on the selected noise bandwidth. C/N0 and net-bit Eb/N0
  use their respective references.
- Equal-PSD multi-carrier sharing and manually specified modem threshold.
- Calculator display precision is reduced in V0.6.1 only in the presentation;
  internal numerical values are not rounded.

See Formula Reference in the running application for individual equations.
The training-material reconciliation and independent standards review are
not represented as completed.
