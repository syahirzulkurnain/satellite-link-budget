# P05 — Core RF and SCPC engine, V0.1

Engineering training implementation, not operational planning software.

## Local setup

Extract the supplied ZIP **directly into the root of the existing private repository** (C:\GitHub\satellite-link-budget). It contains src/, tests/, examples/ and this new docs file. It does not replace the existing README, prototype, or P02/P03 documents.

In the VS Code PowerShell terminal at the repository root:

    python -m unittest discover -s tests -v
    python -m examples.scpc_demo

No pip dependencies or network access are needed. Python 3.10+ required; target is the owner's Python 3.14 environment.

## Scope

SCPC hardware-based forward link only. Separate reusable RF primitives with validated inputs, spherical GEO geometry, explicit saturated/operating power basis, coherent noise reference planes, unit-normalized modem calculations, reciprocal link noise and distinct thermal margin/visibility/transponder-fit verdicts. Code uses exact SI constants by default; workbook approximations can be selected explicitly for compatibility tests. The demonstration is synthetic and not expected to reproduce the existing prototype or original workbook's assumptions exactly.

## Verification and limitations

Automated tests cover unit conversion, invalid inputs, geometry, antenna gain, feeder loss, OBO, noise reference plane, G/T, modem rate, noise combination and SCPC scenario invariants. This does not validate against every original Excel result, actual satellite specifications, interference, atmospheric availability, nonlinear transponder performance or modem-specific thresholds. Coverage-based EIRP, multi-carrier, return link, orbital lab and UI integration are pending. A positive margin is not a guarantee of service.

Do not upload original course slides, original workbook, or sensitive configurations to the public repository.
