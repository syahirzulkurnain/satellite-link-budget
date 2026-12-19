# P09 — Engineering Calculator & Formula Reference (V0.5.0)
20 December 2026 | Project 01: SatLink Lab

## Scope and operation
Practice is replaced by Engineering Calculator. Select a category and calculation,
enter values (including fractional efficiency), and the server automatically
calculates and returns results, units and numeric substitution. Reset example
restores the selected card only. Calculator inputs are independent of link lab
scenarios and are kept in browser memory until reload.

The Formula Reference is generated from the same Python catalog as the
calculator. Every entry opens its calculator; grouped orbit and geometry
calculators expose every equation/result together where inputs are shared.
No external dependencies, internet access, additional packages or advanced
simulation are required.

| Category | Calculators |
|---|---|
| RF & antennas (6) | W to dBW/dBm; dBW to W/dBm; dBm to dBW/W; wavelength; parabolic gain; approximate HPBW |
| Transmit system (4) | Saturated operating power/back-off; feeder component loss; EIRP (ground or payload); equal-PSD power sharing/per-carrier EIRP |
| Propagation (3) | FSPL; other losses; isotropic carrier |
| Receiver & noise (3) | NF to equivalent noise temperature; coherent antenna-input system noise temperature; G/T |
| Link performance (6) | Boltzmann term and C/N0; C/N; combined C/N0; combined C/N; available Eb/N0; thermal margin |
| Modulation & bandwidth (5) | Bits per symbol; gross rate; symbol rate; occupied BW; allocated BW |
| Satellite geometry (1) | Wrapped longitude difference, central angle, range, local-vector look angles, visibility |
| Orbital mechanics (1) | Radius, perigee/apogee, altitude, period, speed, ECI X/Y/Z, geocentric latitude, inertial longitude |

## Engineering choices
- Existing engine functions are reused, including SI constants and the antenna-input
  noise-temperature reference plane. The original compatibility workbook's
  legacy post-feeder convention is not silently substituted.
- Elementary calculator-only functions include dBm-to-dBW subtraction, approximate
  HPBW (70 lambda/D from the training convention), carrier share and margin. The
  HPBW estimate is not a full radiation-pattern model.
- For standalone modem subcalculations the common modem engine uses neutral
  parameters for quantities not relevant to the requested output.
- SI unit conversions are internal. Displayed numeric substitution is rounded for
  readability; actual result calculation uses full precision. Calculator output
  is shown to up to 8 significant digits.
- Manual required Eb/N0, thermal-only margin and simplified fixed payload power
  assumptions are retained. No MODCOD lookup, time propagation, weather
  availability prediction, intermodulation, dynamic transponder or advanced graphics.
- Standalone thermal margin has no geometry/capacity knowledge; note explicitly
  warns users. Orbital calculator rejects Earth intersection rather than returning
  rejected-curve metrics.

## API
POST /api/calculators : {} → array of metadata, field defaults, formula strings,
notes and output labels/units.
POST /api/calculator : {"id":"gain","inputs":{"d":1.2,"eta":0.65,"f":12}}
→ result records with label, value, unit and substituted expression.
No arbitrary user code evaluation. Input validation and existing loopback
Host/Origin restrictions apply.

## UAT residual maintenance
R-01: role-specific longitude/latitude and altitude range messages improved
in geometry and link adapter.
R-02: standalone Satellite Geometry low-elevation training advisory added.
N-01: comparison warns when SCPC noise bandwidth exceeds transponder bandwidth.
R-03 orbit render depth deferred to Project 02.
R-04 Practice replaced.
R-05 Formula Reference expansion delivered (29 calculator cards).
Branding integration remains P10, original branding files and engine unchanged.

## Verification
106 automated tests passed (83 existing + 23 P09 tests). Tests include default
results and missing/boolean inputs across all 29 cards, numeric checks, underlying
engine consistency, range handling and HTTP routes. JavaScript syntax and simulated
DOM smoke tests (29 cards, 25 link stages, navigation, invalid input, reset, live gain)
passed. Actual Windows Chrome acceptance still required.

## Installation
Stop app.py with Ctrl+C. Extract ZIP into repository root; replace changed files.
Run python -m unittest discover -s tests -v (expect 106 tests), then python app.py.
Open http://127.0.0.1:8000 and verify V0.5.0.
