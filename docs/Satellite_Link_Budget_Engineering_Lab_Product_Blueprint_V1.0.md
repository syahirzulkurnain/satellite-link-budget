# Satellite Link Budget Engineering Lab
## Product Blueprint V1.0

**Project:** satellite-link-budget  
**Owner:** Muhammad Syahir Zulkurnain  
**Date:** 20 December 2026  
**Status:** Product scope agreed; implementation and detailed engineering validation pending.

## 1. Product vision

An interactive training companion that teaches learners to understand, calculate, interpret and validate satellite communication link budgets, from orbital mechanics to end-to-end performance.

The product is training-first, not merely a calculator or certified operational planning system. The existing training materials define the learning journey; the Excel Playbook defines the calculation workflow and initial reference results; the application enhances interaction and explanation.

### Intended users

Engineering students, SATCOM technicians, junior engineers, technical instructors and professionals attending refresher training.

### Learning outcomes

A learner should be able to:
- Explain the six Keplerian elements and visualise how each changes an orbit.
- Calculate GEO slant range and understand the implications of antenna look angles.
- Follow RF energy from a transmitting earth station through a bent-pipe satellite to a receiving station.
- Calculate EIRP, path loss, receiver G/T, C/N₀ and C/N, using explicit units.
- Distinguish SCPC full-transponder operation from a carrier sharing a multi-carrier transponder.
- Use supplied coverage-map G/T and EIRP values instead of deriving satellite hardware parameters.
- Analyse forward and return links using the correct transmitting and receiving station parameters.
- Relate modulation, FEC, overhead, roll-off and rate to bandwidth, Eb/N₀ and link margin.
- Interpret trade-offs and independently validate results.

## 2. Source hierarchy and boundaries

- Training Day 1: orbital mechanics, six-element orbit exercise, GEO geometry and look angles (especially pages 15–26).
- Training Day 2: RF fundamentals and staged link budget builder (especially pages 18–27).
- Training Day 3: downlink, SCPC vs multi-carrier, modem rates and end-to-end link verdict (especially pages 2–15).
- Satellite Link Budget Playbook: all 11 sheets are in scope. Its additional coverage-input, return-link, comparison, dashboard and orbital visualisation capabilities are preserved.

Do not reproduce third-party slides, logos or proprietary materials in the released product without permission. Create original explanations, visualisations and synthetic examples. Source PDFs and original workbook should remain outside the Git repository until explicitly cleared for release.

## 3. Functional scope and traceability

| ID | Product capability | Source sheet / lesson | Required learner output |
|---|---|---|---|
| M01 | Orbital Mechanics Lab | 11 Ref · Orbital Elements; Day 1 pp. 21–23 | Adjustable six-element orbit, stepwise geometric construction, 2D/3D views, numerical orbit summary |
| M02 | Satellite Geometry | Day 1 pp. 24–26; calculation sheets | Longitude difference, central angle, slant range, look angles and visibility feedback |
| M03 | SCPC Forward Link | 04 Calc · SCPC | Full-transponder link budget using calculated satellite G/T and EIRP |
| M04 | SCPC Coverage Inputs | 05 Calc · SCPC Coverage | Equivalent SCPC analysis with supplied satellite G/T and EIRP |
| M05 | Multi-Carrier Forward Link | 06 Calc · Multi-Carrier | Transponder and per-carrier EIRP, OBO, power share, modem bandwidth and link performance |
| M06 | Multi-Carrier Coverage Inputs | 07 Calc · MC Coverage | Multi-carrier analysis with supplied satellite coverage G/T and EIRP |
| M07 | Multi-Carrier Return Link | 08 Calc · MC Return Link | Remote-to-gateway analysis using role-specific hardware, geometry and map inputs |
| M08 | Comparative Analysis | 09 Compare · SCPC vs MC | Side-by-side C/N₀, C/N, Eb/N₀, margin, power and bandwidth interpretation |
| M09 | Engineering Dashboards | 01 Dash · SCPC; 02 Dash · Multi-Carrier; 03 Dash · Coverage Map | Consolidated read-only uplink/downlink results with link verdict and key assumptions |
| M10 | Formula Reference | 10 Ref · Formulas; training examples | Equation, symbol definitions, units, substitution, result, assumptions and module reference |

All 11 source sheets are represented. Coverage-input analysis means applying values supplied by a coverage map, not automatically generating or interpolating a geographic footprint. Geographic map ingestion, automated contour extraction, live orbital feeds, and time-dependent propagation are not committed V1 requirements.

## 4. User experience

Recommended modes (implementation details subject to review):
- **Learn:** concept, illustrative examples and formula walkthrough.
- **Calculate:** editable inputs, visible intermediate steps and live results.
- **Compare / Experiment:** change parameters or compare like-for-like scenarios.
- **Practice:** complete an exercise, then reveal solution and validate answers.

Use original diagrams, readable technical tables and standard unit notation. Default language: English, consistent with the training materials. Keep explanations concise but do not hide the mathematical steps. Form inputs and results must distinguish editable parameters, constants, derived results and reference-only values.

## 5. Calculation model

Preserve the five-stage signal path:
1. Transmitting station: RF generation, feeder loss, antenna gain and EIRP.
2. Uplink propagation: geometry, FSPL and additional path losses.
3. Satellite: reception, G/T, uplink C/N₀, transponder operating point and retransmission.
4. Downlink propagation: independent geometry and path losses.
5. Receiving station: receive gain, noise temperature, G/T and downlink C/N₀.

Then combine link noise, calculate modem rate and bandwidth, determine available Eb/N₀, compare against required Eb/N₀, and report link margin and status.

Hardware-derived and specified/coverage-map G/T and EIRP must be explicit alternative input modes. Reuse the same calculation functions across modules; changing direction must change the station roles and correct geographic reference points, not just the labels.

## 6. Engineering validation plan

Maintain a private compatibility baseline against the Excel workbook and a separately validated engineering baseline. Document every numerical difference with its rationale. Use independent test cases with approved synthetic inputs for the public repository. Do not claim real-world availability or guaranteed modem operation based solely on positive calculated margin.

Initial comparison of training Day 3 pp. 14–15 against the workbook (rounded values):

| Metric | Training reference | Excel reference |
|---|---:|---:|
| Multi-carrier uplink C/N₀ (dB-Hz) | 102.18 | 102.18 |
| Downlink C/N₀ (dB-Hz) | 97.28 | 97.29 |
| Total C/N₀ (dB-Hz) | 96.06–96.07 | 96.07 |
| Total C/N (dB) | 26.21 | 26.21 |
| Available Eb/N₀ (dB) | 25.56 | 25.56 |
| Link margin (dB) | +19.06 | +19.06 |

These comparisons are private development evidence, not proof of full model validation. Earlier independent SCPC reproduction matched 16 selected workbook outputs; the remaining sheets and assumptions still require detailed verification.

### Open engineering issues

- Preserve the intentional full-transponder versus narrower-carrier training comparison while distinctly labelling transponder bandwidth, occupied bandwidth, allocated bandwidth and receiver noise bandwidth.
- Harmonise receiver gain/noise-temperature reference planes and distinguish calculated versus specified G/T.
- Confirm whether coverage EIRP represents saturation or the operating point; apply OBO exactly once.
- Document equal power spectral density assumption behind bandwidth-proportional multi-carrier power sharing.
- Use consistent constants and document their difference from training approximations.
- Clarify assumed modem threshold, target BER and implementation/design margin; allow user input.
- Make geometry visibility and invalid-input checks explicit.
- Reconcile nominal carrier labels and stale static comparison text with live calculations.
- Document simplified thermal-noise and transponder models and omitted interference/nonlinear effects.

## 7. Delivery sequence

| Phase | Deliverable | Exit criteria |
|---|---|---|
| P00 | Development environment | Python, Git, VS Code, project virtual environment verified |
| P01 | Private repository | Local clone and clean status verified |
| P02 | Product blueprint | Scope, traceability and learning outcomes agreed |
| P03 | Engineering baseline | Full formula register, input/output dictionary, test cases and assumptions reviewed |
| P04 | Learning & UX architecture | Screen flow, module structure and sample exercise reviewed |
| P05 | RF calculation core | Geometry, RF primitives, SCPC engine tested independently |
| P06 | Extended link labs | Multi-carrier, coverage-input and return-link engines tested |
| P07 | Orbital lab and interactive views | Six-element visualisation and staged diagrams demonstrate correct relationships |
| P08 | Dashboards and comparison | Live, traceable outputs and explanation of trade-offs |
| P09 | Practice and reference | Original worked examples, formula lookup, answer validation |
| P10 | Integration and V&V | Complete acceptance checks, reproducible tests, documentation |
| P11 | Release | Public-data and rights review, chosen licence, versioned release and demo |

## 8. Acceptance criteria

- All 11 sheet capabilities trace to a working product function.
- Every major calculation shows formula, inputs, units, intermediate results and output.
- Changing a valid input updates dependent outputs consistently; invalid inputs are rejected with useful feedback.
- SCPC, multi-carrier, coverage-input and return-link calculations use the same well-tested underlying RF functions where appropriate.
- Dashboard values exactly reflect the active scenario; comparison identifies bandwidth and power assumptions.
- Orbital lab displays the effect of each element and distinguishes inertial orientation from Earth-fixed longitude.
- Representative reference results reproduce within an agreed numerical tolerance (proposed: ±0.01 dB for identical assumptions, with separate tolerances for other quantities).
- Original exercises and visualisations are understandable without proprietary slides.
- Public demo and repo contain no unreleased operational details, secret keys or unapproved third-party assets.
- A trainee can run the documented workflow and reach an interpretable link verdict without editing source code.

## 9. Decisions still open

- Final implementation stack and deployment (Python engine proposed; frontend selection pending).
- Exact interactive layout and release increments.
- Whether to include bilingual support, exercise scoring or instructor-specific features.
- Final formula validation and approval of numerical tolerances.
- Public-release licence and approval of publishable reference examples.

No production code or original source files have been modified in this phase.

