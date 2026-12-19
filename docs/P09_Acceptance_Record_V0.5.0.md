# P09 — Engineering Calculator acceptance record

Date: 20 December 2026
Build: V0.5.0
Scope: SatLink Lab Project 01 — offline training software.

## Evidence
- Windows automated tests: 106/106 passed, based on the developer's terminal output.
- Chrome targeted UAT: PASS; 29/29 calculators tested (23 PASS, 6 PARTIAL PASS, 0 FAIL).
- Seven of seven supplied numerical reference cases verified by the tester.
- 29/29 Formula Reference Open buttons and corresponding equations verified.
- All five residual V0.4.1 issues in scope reported closed.
- Five default link margins unchanged: 19.26, 18.73, 12.18, 10.83, 10.54 dB.
- No browser console errors reported.

P09 functional acceptance is recommended. The user confirms this by committing
the accepted build. This is not independent accredited engineering certification
or final V1.0 release acceptance.

## Open low-severity backlog
| ID | Finding | Proposed disposition |
|---|---|---|
| NEW-01 | Internal parameter names in path-loss validation | Maintenance polish |
| NEW-02 | Incorrect quantity/unit in occupied and allocated BW error message | Maintenance polish |
| NEW-03 | Generic linear input validation (power/system temperature) | Maintenance polish |
| NEW-04 | Calculator geometry range validation not field-specific | Maintenance polish |
| NEW-05 | Negative squared intermediates not parenthesised in elevation substitution | Correct educational notation before final release |
| NEW-06 | Symbol clash for symbol rate and satellite radius; Boltzmann term unit | Review reference notation and reciprocal sign/unit convention before release; do not blindly adopt the tester's suggested dBW/K/Hz label for the negative logarithm |
| NEW-07 | Excess displayed precision, especially approximate HPBW | Maintenance polish; preserve full internal precision |

R-03 orbital rendering depth remains deferred to Project 02. Advanced graphics,
animation, MODCOD lookup and intermodulation are outside Project 01.
Original training slides and workbook remain private reference material.
Developer will review features individually and identify changes before any
broader content reconciliation. Material formula errors must be corrected
before release; output consistency alone is not proof of scientific validity.

## Test limitations
Chrome browser-only UAT at 1054 x 727; narrower windows, other browsers,
accessibility and independent accredited numerical certification not covered.
The tester did not run the Python tests; their pass status comes from the
developer's Windows terminal output.
