# Validation summary — V1.0.0

## Evidence recorded during development

| Evidence | Result | Scope |
|---|---:|---|
| SCPC workbook comparator | 32/32 | Selected cached output cells, legacy conventions |
| Extended workbook comparator | 134/134 | Four additional scenarios, selected cached output cells |
| Orbital workbook comparator | 11/11 | Selected cached orbital outputs |
| Combined workbook comparator count | 177/177 | These selected outputs only, not every workbook cell |
| Windows automated suite V0.5.0 | 106/106 | Developer's terminal transcript |
| V0.6.0 automated suite | 111/111 | Assistant build environment; developer confirmed visual branding check |
| V0.6.1 automated suite | 118/118 | Assistant and Windows developer environments |
| V0.6.1 calculator default comparison | 29/29 | All result vectors exactly equal to V0.6.0 |
| P09 browser UAT | 23 pass / 6 partial / 0 fail | 29 calculators; prior seven low observations addressed in V0.6.1 |
| P09 numerical reference examples | 7/7 | Tester recomputation; not accredited certification |
| P09 reference navigation | 29/29 | Reference links to calculators |

## P11 disposition (implementation)

- NEW-01: readable field names for atmospheric, rain, polarisation and pointing losses.
- NEW-02: occupied/allocated bandwidth errors identify actual quantity and unit.
- NEW-03: named positive-input checks for power, saturated power and system temperature.
- NEW-04: station/satellite geometry range errors identify role and field.
- NEW-05: parentheses around signed squared terms in elevation substitution.
- NEW-06: distinct symbol-rate and satellite-radius names; negative logarithmic
  Boltzmann constant defined and positive correction explicitly identified.
- NEW-07: six significant digits in calculator numbers and substitutions,
  approximate HPBW specifically identified and usually displayed to 2 decimals.
  Small nonzero HPBW values retain significant figures.

Seven regression tests added. Owner reported visual acceptance.
No RF or orbital core mathematics changed. Previous workshop validation is
compatibility with selected cached outputs, not independent scientific validation.

Run `python -m unittest discover -s tests -v` from repository root.
Existing local workbook scripts can be rerun against an authorised private workbook;
do not distribute its content or real scenario values in a public repository.

## Packaging and release acceptance

- V0.6.1: 125/125 tests passed on Windows after launcher remediation.
- Packaged Windows x64 self-test passed: 29 calculator calls and three local
  branding assets. Owner reported successful executable launch without alert.
- P13: owner accepted the preview; separate clean-PC test was deferred, not passed.
- V1.0.0: 125/125 tests passed in the assistant build environment; Windows
  release-build rerun and exact archive acceptance pending.
- macOS and other package architectures not independently tested.
- Owner confirmed there is no sensitive information in the repository and
  declined independent inspection; no independent repository/history audit
  is claimed.

Course-specific source/abbreviation reconciliation and independent scientific
certification have not been completed. Material findings should be corrected
in subsequent maintenance releases if identified. No RF/orbit core changes
were made in V1.0.0.
