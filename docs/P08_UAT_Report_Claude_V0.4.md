# UAT Report: Satellite Link Budget Engineering Lab V0.4

Test date: 20 December 2026
Application under test: http://127.0.0.1:8000 (Python engine, V0.4)
Tester role: Software QA Engineer and SATCOM Training Product Tester
Test method: browser-based black-box testing in Chrome only, with synthetic training inputs only. I did not read, modify or install anything.

---

## A. Executive Summary

Overall verdict: CONDITIONAL PASS.

All twelve modules load and respond. Every editable input drives its outputs, and stage navigation and the resets work. I recomputed the core orbital, geometry and link budget results by hand, and they agree with the engine to the displayed precision. I found no Critical or High defects, and the browser console recorded no errors during the session.

Seven Medium items should be closed before the product goes to students. Four are functional:

1. A satellite below the horizon is drawn as if it were visible.
2. A positive link margin is still shown when the status reads NOT VISIBLE.
3. An invalid orbit leaves a blank plot.
4. The comparison module fails silently on invalid input.

Three are engineering modelling gaps:

1. SCPC C/N is measured in a 36 MHz noise bandwidth for a 6.87 MHz carrier.
2. The required Eb/N₀ does not change when the modulation or FEC rate changes.
3. The multi-carrier modules include no intermodulation term.

| Category | Critical | High | Medium | Low | Informational |
| --- | --- | --- | --- | --- | --- |
| Functional issues (UAT) | 0 | 0 | 4 | 11 | 0 |
| Engineering observations (ENG) | 0 | 0 | 3 | 3 | 0 |
| Informational notes (INF) | 0 | 0 | 0 | 0 | 14 |
| Total | 0 | 0 | 7 | 14 | 14 |

Functional testing and numerical certification are reported separately. A value marked as verified means I recomputed it by hand from standard formulas for the default examples and selected variations. That confirms the engine is consistent with its own formulas. It is not an independent certification against an accredited link budget or orbit propagation tool.

---

## B. Test Results by Module

PASS means I saw the behaviour directly in the browser. NOT TESTED and NOT AVAILABLE are never counted as PASS. Issue IDs refer to section C, D or the informational notes.

### 1. General User Interface

| Test | Result | Notes |
| --- | --- | --- |
| All 11 navigation items open their module | PASS | The active item is highlighted correctly |
| Header, version badge and footer disclaimer | PASS | Consistent on every page |
| Layout at a 967 x 727 viewport | PASS with issue | The sidebar overflows and its labels wrap (UAT-11) |
| Broken buttons or missing content | PASS | None found |
| Label consistency across modules | PASS with issue | UAT-12 |
| Browser console errors | PASS | None recorded |
| Backend behaviour | PASS | Calculations go to /api endpoints. Invalid inputs return HTTP 400 and the page handles it (INF-01). |

### 2. Orbital Mechanics

| Test | Result | Notes |
| --- | --- | --- |
| RAAN 60 to 120° | PASS | Inertial longitude moves by exactly 60°. Latitude is unchanged. |
| Inclination 45 to 90° | PASS | Latitude 30.00°, Z = 5352.9 km, verified |
| Argument of perigee 30 to 90° | PASS | Z changes sign as expected (argument of latitude 210°) |
| Eccentricity 0.3 to 0 | PASS | Perigee and apogee both 10000 km, speed 6.31 km/s |
| True anomaly 0° and 180° | PASS | Altitude 622 km at perigee and 6622 km at apogee |
| Semi-major axis 10000 to 42000 km | PASS | Period 1427.7 min, and the plot rescales correctly |
| Numerical outputs at the default orbit | PASS | All eight metrics verified (section D) |
| All six construction stages | PASS | Each stage redraws and shows its own explanation |
| Drag to rotate | PASS | The view rotates smoothly |
| Reset orbit | PASS | Restores the elements and the view orientation |
| Invalid orbit (a = 7000 km, e = 0.6) | PASS with issue | Rejected by the engine, but the plot goes blank (UAT-03) |
| Rapid slider changes | PASS | 36 rapid changes settled on the correct final value (INF-05) |
| Usefulness of explanations for students | Partial | Correct but brief (section E) |

### 3. Satellite Geometry

| Test | Result | Notes |
| --- | --- | --- |
| Default case (4°N, 102°E, satellite at 100°E, 35786 km) | PASS | Slant range 35808.9 km, elevation 84.73°, azimuth 206.59°, verified |
| Earth station latitude 45° | PASS | Elevation 38.13°, azimuth 182.83° |
| Earth station longitude 110° | PASS | Elevation 77.34°, azimuth 248.42° |
| Satellite altitude 20000 km | PASS | Slant range 20025.6 km |
| Satellite below the horizon (20°E and 30°W) | PASS with issue | Negative elevation and "Below horizon" are shown, but the diagram is misleading (UAT-01) |
| Invalid latitude (95° and −91°) | PASS | Clear message: latitude must be between −90 and 90 degrees |
| Invalid longitude 400°, altitude 0 and −500 km, empty fields | PASS with issue | All rejected, but some messages expose internal variable names (UAT-04) |
| Latitude 90° (pole) | PASS | Azimuth is correctly left undefined (INF-08) |
| Reset | NOT AVAILABLE | There is no reset control (UAT-07). I restored the defaults by retyping them. |

### 4 to 8. Link Budget Modules

I took each module through all five stages and exercised every input group, including both selector options.

| Test | SCPC Forward | SCPC Coverage | MC Forward | MC Coverage | MC Return |
| --- | --- | --- | --- | --- | --- |
| Default margin (dB) | 19.26 | 18.73 | 12.18 | 10.83 | 10.54 |
| All five stages selectable | PASS | PASS | PASS | PASS | PASS |
| Editable inputs update outputs | PASS | PASS | PASS | PASS | PASS |
| Doubling power raises uplink EIRP by 3.01 dB | PASS | PASS | PASS | PASS | PASS |
| Doubling dish diameter raises gain by 6.02 dB | PASS | PASS | PASS | PASS | PASS |
| More propagation loss reduces margin | PASS | PASS | PASS | PASS | PASS |
| Zero transmit power rejected | PASS with issue (UAT-05) | PASS with issue | PASS with issue | PASS with issue | PASS with issue |
| Other invalid inputs rejected | PASS | PASS | PASS | PASS | PASS |
| OBO not applied twice on the operating power basis | PASS | PASS | PASS | PASS | Not applicable (INF-13) |
| Equal-PSD share rises with occupied bandwidth | Not applicable | Not applicable | PASS | PASS | PASS |
| Previous Stage and Next Stage, disabled at the ends | PASS | PASS | PASS | PASS | PASS |
| Reset example | PASS | PASS | PASS | PASS | PASS |
| Dashboard matches the module | PASS | PASS | PASS | PASS | PASS |
| Formulas and units in the walkthrough | PASS with gaps | PASS with gaps | PASS with gaps | PASS with gaps | PASS with gaps |
| Rapid input changes | PASS | Not repeated | Not repeated | Not repeated | Not repeated |

These invalid inputs were all rejected with a message: negative OBO, aperture efficiency above 1, zero diameter, negative feeder loss, zero frequency, an empty power field, negative additional loss, zero altitude, FEC rate above 1 and a zero net rate.

The return link puts the gateway and remote terminal in the right places:

| Stage | What it uses |
| --- | --- |
| 1. Remote terminal transmit | 1.8 m dish, 20 W operating power |
| 2. Uplink propagation | Terminal location (6°N, 116°E) |
| 4. Downlink propagation | Gateway location (4°N, 102°E) |
| 5. Gateway receive | 2.4 m dish |

### 9. SCPC vs Multi-Carrier Comparison

| Test | Result | Notes |
| --- | --- | --- |
| MC satellite OBO at 1, 4 and 10 dB | PASS | Bars and figures update. The Eb/N₀ difference is −4.54, −7.08 and −12.71 dB. |
| SCPC noise bandwidth at 36 and 6.87 MHz | PASS | SCPC C/N moves from 19.23 to 26.42 dB. C/N₀ and Eb/N₀ stay unchanged, which is correct. |
| Inheritance from the SCPC lab | PASS | An SCPC satellite OBO of 3 dB carried through to the comparison |
| Invalid OBO (−2 dB) and noise bandwidth (0 MHz) | FAIL | The column blanks with no message (UAT-06) |
| MC OBO set below the SCPC OBO | PASS with note | Shows a negative "Additional satellite OBO" (INF-14) |
| Understandability | PASS | The closing note on C/N versus C/N₀ is strong. The C/N row is confusing (ENG-01). |
| Reset | NOT AVAILABLE | There is no reset control (UAT-07). I restored the defaults manually. |

### 10. Engineering Dashboards

| Test | Result | Notes |
| --- | --- | --- |
| All five scenarios selectable | PASS | Each matches its module to 0.01 dB |
| Live values after editing a lab | PASS | 200 W in the SCPC lab showed as a 20.70 dB margin |
| Lab in an invalid state | PASS with note | Shows INVALID INPUT and the reason (INF-06) |
| Review dashboard from Stage 5 | PASS | Opens with the same scenario preselected (INF-04) |
| Edit lab inputs | PASS with issue | Returns to the correct lab but always at Stage 1 (UAT-14) |

### 11. Formula Reference

| Test | Result | Notes |
| --- | --- | --- |
| Renders, with readable notation and units | PASS | 14 formulas, units stated |
| Complete against the formulas the modules use | FAIL | Many formulas used by the modules are missing (section D, D4) |

### 12. Practice

| Test | Result | Notes |
| --- | --- | --- |
| Correct answer 13.01 | PASS | Accepted |
| Wrong answers 10, 12.99 and −13.01 | PASS | Rejected with a useful hint |
| Empty and non-numeric input | PASS | Prompts the student to enter a value |
| Tolerance and decimal format | PASS with issue | UAT-10 |
| Show solution | PASS | Correct worked solution, with the reference unit explained |

I tested this module as it stands. It is due to be replaced by the Engineering Calculator, so I am not recommending any expansion.

---

## C. Bugs and Functional Issues

### UAT-01: Below-horizon path drawn as visible

| Field | Detail |
| --- | --- |
| Module | Satellite Geometry |
| Steps to reproduce | 1. Keep the earth station at 4°N, 102°E and the altitude at 35786 km. 2. Set the satellite longitude to −30 (or 20). 3. Scroll to Line-of-sight geometry. |
| Expected behaviour | The path is drawn as blocked (dashed or red), with a local horizon line and an elevation annotation |
| Actual behaviour | At an elevation of −47.72°, a solid orange slant range line runs straight through the Earth disc. It looks the same as a visible link. |
| Severity | Medium |

### UAT-02: Positive margin shown while NOT VISIBLE

| Field | Detail |
| --- | --- |
| Module | SCPC Forward Link (shared behaviour in all link modules) |
| Steps to reproduce | 1. Open Stage 2. 2. Set the satellite longitude to 20 (elevation −0.72°). 3. Read the headline cards and the dashboard. |
| Expected behaviour | Margin, C/N and Eb/N₀ are hidden or marked not applicable when the satellite is below the horizon |
| Actual behaviour | The status reads NOT VISIBLE, but the cards still show a 17.82 dB margin, a C/N₀ of 93.35 dB‑Hz and an Eb/N₀ of 24.32 dB |
| Severity | Medium |

### UAT-03: Invalid orbit gives a blank plot and no guidance

| Field | Detail |
| --- | --- |
| Module | Orbital Mechanics |
| Steps to reproduce | Set the semi-major axis to 7000 km and the eccentricity to 0.6 (perigee radius 2800 km) |
| Expected behaviour | The Earth and the rejected orbit stay on screen, the perigee radius is shown against the Earth radius, and the student is told which combination is allowed |
| Actual behaviour | The plot goes completely blank, Earth included, and all the metrics disappear. The only message reads "perigee intersects or touches the model Earth". The sliders allow this combination freely. |
| Severity | Medium |

### UAT-04: Error messages expose internal parameter names

| Field | Detail |
| --- | --- |
| Module | Satellite Geometry and all link modules |
| Steps to reproduce | 1. Clear the Altitude or Latitude field in Satellite Geometry. 2. In any link module, set Additional uplink losses to −1. 3. Clear the HPA power field. |
| Expected behaviour | The message names the field as it is labelled on screen, in sentence case |
| Actual behaviour | The messages read "alt must be a finite number", "gLat must be a finite number", "atmosphere_db must be nonnegative" and "power must be a finite number" |
| Severity | Low |

### UAT-05: Zero transmit power message does not name the field

| Field | Detail |
| --- | --- |
| Module | All five link budget modules |
| Steps to reproduce | In Stage 1, set the HPA power to 0 W or −50 W |
| Expected behaviour | A message such as "Transmit power must be greater than 0 W", shown against the field |
| Actual behaviour | The calculation is correctly blocked, but the message reads "linear ratio must be positive" and does not say which field is wrong |
| Severity | Low |

### UAT-06: Comparison module fails silently on invalid input

| Field | Detail |
| --- | --- |
| Module | SCPC vs Multi-Carrier |
| Steps to reproduce | 1. Set MC satellite OBO to −2. 2. Restore it, then set SCPC noise bandwidth to 0. |
| Expected behaviour | A validation message, with any values that are unaffected still shown |
| Actual behaviour | The affected column blanks to dashes with no message. "Additional satellite OBO −3.00 dB" is still displayed. A zero noise bandwidth also blanks the SCPC EIRP and C/N₀, which do not depend on it. |
| Severity | Medium |

### UAT-07: Two modules have no reset control

| Field | Detail |
| --- | --- |
| Module | Satellite Geometry, SCPC vs Multi-Carrier |
| Steps to reproduce | Change any input, then look for a reset control |
| Expected behaviour | A Reset example button, as in the other modules |
| Actual behaviour | There is none. The defaults have to be retyped. |
| Severity | Low |

### UAT-08: Noise bandwidth wider than the transponder is accepted

| Field | Detail |
| --- | --- |
| Module | SCPC Forward Link |
| Steps to reproduce | In Stage 3, set Receiver noise bandwidth to 50 MHz with a 36 MHz transponder |
| Expected behaviour | A warning that the noise bandwidth is wider than the transponder |
| Actual behaviour | Accepted without comment. C/N drops to 17.80 dB. |
| Severity | Low |

### UAT-09: Bandwidth exceeding the transponder is handled differently in each module

| Field | Detail |
| --- | --- |
| Module | SCPC Forward Link, Multi-Carrier Forward Link |
| Steps to reproduce | In Stage 3 of each module, set the transponder bandwidth to 5 MHz (the occupied bandwidth is 6.87 MHz) |
| Expected behaviour | The same handling in both modules, with the margin suppressed |
| Actual behaviour | SCPC shows the status "BANDWIDTH EXCEEDS TP" but still shows a 19.26 dB margin. Multi-carrier blocks the calculation with "carrier power fraction must be at most 1". |
| Severity | Low |

### UAT-10: Practice answer tolerance and feedback

| Field | Detail |
| --- | --- |
| Module | Practice |
| Steps to reproduce | 1. Enter 13, 13.02, 12.99 and 13,01 in turn and press Check answer each time. 2. Clear the field and press Show solution. |
| Expected behaviour | A tolerance consistent with "Answer to two decimal places", and clear feedback when a comma is used as the decimal mark |
| Actual behaviour | 13 and 13.02 are accepted, but 12.99 is rejected, so the tolerance is uneven around 13.01. "13,01" returns "Enter a value first". That message stays on screen above the solution. |
| Severity | Low |

### UAT-11: Sidebar overflows at a typical laptop height

| Field | Detail |
| --- | --- |
| Module | Navigation sidebar |
| Steps to reproduce | Open SCPC vs Multi-Carrier or Formula Reference in a 727 px high viewport and scroll |
| Expected behaviour | All eleven items visible without wrapping |
| Actual behaviour | The sidebar content (711 px) is taller than the space for it (651 px). A scrollbar appears, the labels wrap onto two lines and Practice drops out of view. |
| Severity | Low |

### UAT-12: Inconsistent labels and subtitle

| Field | Detail |
| --- | --- |
| Module | Satellite Geometry and the link modules |
| Steps to reproduce | Compare the field labels and the Satellite Geometry subtitle |
| Expected behaviour | Consistent labelling |
| Actual behaviour | The link modules say "Satellite longitude (°E)" and Satellite Geometry says "Satellite longitude (°)". The Geometry subtitle describes a geostationary satellite, but the altitude can be set to any value. |
| Severity | Low |

### UAT-13: A geostationary orbit cannot be built

| Field | Detail |
| --- | --- |
| Module | Orbital Mechanics |
| Steps to reproduce | Drag the semi-major axis slider to its maximum |
| Expected behaviour | It is possible to build a GEO orbit (42164 km) |
| Actual behaviour | The maximum is 42000 km in 100 km steps. Period 1427.7 min, against 1436.1 min for GEO. |
| Severity | Low |

### UAT-14: Edit lab inputs always returns to Stage 1

| Field | Detail |
| --- | --- |
| Module | Engineering Dashboards |
| Steps to reproduce | From Stage 5 of any link module, press Review dashboard, then Edit lab inputs |
| Expected behaviour | Return to the stage last viewed |
| Actual behaviour | Returns to Stage 1 |
| Severity | Low |

### UAT-15: Orbit view lacks depth cues

| Field | Detail |
| --- | --- |
| Module | Orbital Mechanics |
| Steps to reproduce | Default orbit, Semi-major axis stage, default view |
| Expected behaviour | The Y axis is visible, and the parts of the orbit behind the Earth are hidden or dimmed |
| Actual behaviour | At the default scale the Y axis is hidden inside the Earth. The orbit line is drawn over the Earth disc with no depth cue. |
| Severity | Low |

---

## D. Engineering and Formula Observations

### D1. Hand verification of default examples

| Quantity | Check performed | Displayed | Agreement |
| --- | --- | --- | --- |
| Orbit radius and altitude (a = 10000 km, e = 0.3, ν = 120°) | r = a(1 − e²)/(1 + e cos ν) = 10705.9 km, with Re = 6378 km | 4327.9 km | Match |
| Orbital period | 2π√(a³/μ), μ = 398600.4 km³/s² | 165.9 min | Match |
| Orbital speed | Vis-viva equation | 5.88 km/s | Match |
| ECI position, latitude, inertial longitude | Perifocal to ECI rotation by Ω, i and ω | −7913.8 / −6136.9 / 3785.1 km, 20.70°, −142.21° | Match |
| GEO geometry (4°N, 102°E to 100°E) | Central angle, slant range, elevation, azimuth | 4.47°, 35808.9 km, 84.73°, 206.59° | Match |
| Gateway antenna gain (2.4 m, 14.2 GHz, η 0.65) | 10 log[η(πDf/c)²] | 49.19 dBi | Match |
| Gateway EIRP | 20 dBW − 1 dB OBO − 1.5 dB feeder + 49.19 dBi | 66.69 dBW | Match |
| Feeder loss from components | 25 m × 0.04 + 0.3 + 2 × 0.1 | 1.50 dB | Match |
| Uplink and downlink FSPL | 20 log(4πdf/c) | 206.57 and 205.33 dB | Match |
| Satellite and terminal G/T | G − 10 log T | 9.56 and 23.61 dB/K | Match |
| Satellite noise temperature chain | Ta/L + Tphys(1 − 1/L) + Te(LNA) = 312.7 K at the LNA input | G/T 9.75 dB/K | Match |
| Terminal noise temperature chain | The same method gives 139.0 K | G/T 23.64 dB/K | Match |
| Satellite EIRP | 19.03 dBW − 1 − 1.5 + 36 | 52.53 dBW | Match |
| Uplink, downlink and total C/N₀ | Ciso + G/T + 228.6, then the reciprocal sum | 97.27, 98.41, 94.79 dB‑Hz | Match |
| Gross rate, symbol rate, occupied and allocated bandwidth | 8/(0.75 × 0.95 × 0.98), QPSK, α 0.2, guard 0.05 | 11.46 Mbps, 5.73 MBd, 6.87 MHz, 7.22 MHz | Match |
| Available Eb/N₀ and margin | 94.79 − 10 log(8 × 10⁶), then minus 6.5 dB | 25.76 and 19.26 dB | Match |
| Multi-carrier power share | 10 log(6.87/36) | −7.19 dB | Match |
| Return link downlink | 53 − 4 − 7.19 dBW, gateway G/T 26.11 dB/K | 41.81 dBW, 90.26 dB‑Hz | Match |

### D2. Required engineering checks

| Check | Result |
| --- | --- |
| More transmit power gives more uplink EIRP | Confirmed in all five modules: +3.01 dB per doubling |
| A larger dish gives more antenna gain | Confirmed: +6.02 dB per doubling |
| More propagation loss gives less margin | Confirmed for uplink and downlink in all modules. In SCPC Forward, 5 dB of uplink loss cut the margin from 19.26 to 16.58 dB. |
| Operating power is not backed off twice | Confirmed. Selecting the operating basis hides the OBO field (20.00 dBW used directly) and the walkthrough says not to subtract OBO again. The coverage EIRP basis behaves the same way. |
| Wider occupied bandwidth gives a larger carrier power fraction (equal-PSD model) | Confirmed. A roll-off of 0.35 moves the share from −7.19 to −6.68 dB. A 16 Mbps net rate moves it to −4.18 dB. |
| Gateway and terminal roles in the return link | Confirmed correct (section B) |

### D3. Modelling observations

#### ENG-01: Noise bandwidth used for C/N differs between modules

| Field | Detail |
| --- | --- |
| Observation | The SCPC modules measure C/N in a 36 MHz receiver noise bandwidth, but the carrier occupies only 6.87 MHz. The multi-carrier modules use the occupied bandwidth. |
| Effect | SCPC C/N is shown 7.2 dB lower than the carrier actually sees. In the comparison, multi-carrier appears to have the better C/N (19.34 against 19.23 dB) even though its Eb/N₀ is 7.08 dB worse. The margin is unaffected because it is calculated from Eb/N₀. |
| Severity | Medium |

#### ENG-02: Required Eb/N₀ is not linked to the MODCOD

| Field | Detail |
| --- | --- |
| Observation | Required Eb/N₀ is a free input. It stays at 6.5 dB when the modulation changes from QPSK to 8PSK, 16APSK or 32APSK, and when the FEC rate changes. |
| Effect | The SCPC margin stays at 19.26 dB whatever the modulation. That teaches the wrong lesson about choosing a MODCOD. |
| Severity | Medium |

#### ENG-03: No intermodulation term in multi-carrier operation

| Field | Detail |
| --- | --- |
| Observation | Multi-carrier operation at 4 dB OBO includes no C/IM contribution. Total C/N₀ combines only the uplink and downlink thermal noise. |
| Effect | Students see the power lost to back-off but not the linearity benefit that justifies it |
| Severity | Medium |

#### ENG-04: Fixed transponder operating point is not stated

| Field | Detail |
| --- | --- |
| Observation | Raising the uplink EIRP improves the uplink C/N₀ but never changes the downlink EIRP. The model has no input back-off, transponder gain or power-equivalent bandwidth relationship. |
| Effect | This is acceptable for forward links, but it hides how much the downlink depends on uplink drive in a return link. The simplification should be stated on the page. |
| Severity | Low |

#### ENG-05: "Full-transponder" label does not match the scenario

| Field | Detail |
| --- | --- |
| Observation | The SCPC Forward scenario is described as full-transponder, but its single 6.87 MHz carrier uses only 19% of the 36 MHz transponder while taking all of the power |
| Effect | An inconsistent label that is likely to confuse students comparing it with the equal-PSD case |
| Severity | Low |

#### ENG-06: No minimum elevation threshold

| Field | Detail |
| --- | --- |
| Observation | A terminal at 0.91° elevation (latitude −80°) shows a positive margin of 18.69 dB with no warning. Additional losses do not scale with elevation. |
| Effect | Students may accept links that would be unusable in practice |
| Severity | Low |

### D4. Formula Reference gaps

The Formula Reference lists 14 formulas, and they are readable with correct units. The modules compute the following quantities, but the reference does not list them.

| Area | Missing formula or constant |
| --- | --- |
| Orbit | Orbit radius r = a(1 − e²)/(1 + e cos ν), perigee and apogee radius, period, vis-viva speed, perifocal to ECI rotation, the constants μ and Re |
| Geometry | Central angle, slant range, elevation, azimuth, the visibility condition |
| Transmit side | The operating power basis (no OBO), feeder loss built from cable, filter and connector losses, satellite EIRP = Psat − OBO − Lfeed + G |
| Propagation | Isotropic received carrier Ciso = EIRP − FSPL − Lother. Lpath appears in the C/N₀ formula but is never defined. |
| Noise | System noise temperature of the antenna, feeder and LNA chain, and the constant 10 log k = −228.6 dBW/K/Hz |
| Modem | Symbol rate Rs = Rgross/log₂M, allocated bandwidth = Bocc(1 + guard fraction) |

The notation also needs tidying:

1. The Combined C/N₀ formula has no left-hand symbol.
2. The Power share formula has no symbol.
3. The Transmit power formula covers only the saturated basis with OBO.
4. The exponent in Combined C/N₀ is cramped and hard to read.

---

## E. UI/UX and Training Effectiveness

The Follow the signal structure is the product's strongest training feature. It walks the student along the physical path from transmitter to receiver, and the End-to-end assessment panel stays in view so the effect of each input is always visible. The weaker areas are how deep the explanations go and how the lab behaves once a student leaves the valid range.

| Area | Strength | Shortfall |
| --- | --- | --- |
| Layout and consistency | Uniform card layout across all the link modules. The headline cards change colour on invalid input. | The sidebar overflows at common laptop heights (UAT-11), and two modules have no Reset (UAT-07) |
| Calculation walkthrough | Stage 1 shows the numbers substituted into the equation (19.00 − 1.50 + 49.19 = 66.69 dBW), which is ideal | Stages 2 to 5 show the formula and results but not the substituted numbers. Stage 5 shows the Eb/N₀ equation but not its value. The noise temperature chain result is hidden, and in component mode the feeder loss breakdown is not shown (INF-10). |
| Orbital Mechanics explanations | The six construction stages build the orbit in the right order | One sentence per stage, with no operational context (for example inclination and ground coverage, or eccentricity and Molniya orbits) |
| Geometry diagram | A clear schematic for visible satellites | No cue for a blocked path (UAT-01), no horizon line and no elevation arc |
| Error handling | Validation is broad, and every invalid case I tried was rejected | Messages are raw lowercase engine strings, some with internal names (UAT-04, UAT-05). The comparison module fails silently (UAT-06). |
| SCPC vs Multi-Carrier | The note that a narrower noise bandwidth improves C/N without changing C/N₀ is an excellent teaching point | The dB bars start at zero, which distorts the visual differences. The C/N row appears to contradict the Eb/N₀ row (ENG-01). |
| Dashboards | Live, read-only, preselects the last lab and matches every module | Edit lab inputs always returns to Stage 1 (UAT-14) |
| Input guidance | Labels carry units | No tooltips, typical ranges or hints. A student cannot tell that 0.65 aperture efficiency or 150 K are representative values rather than arbitrary ones. |
| Walkthrough consistency | Formulas are shown in every stage | Stage 2 shows only the FSPL formula, while Stage 4 shows the full Ciso formula (INF-11) |
| Safety framing | The footer disclaimer correctly marks the tool as synthetic and not for operational planning | None |

---

## Informational Notes

These are observations rather than defects, recorded for completeness.

| ID | Module | Note |
| --- | --- | --- |
| INF-01 | All | Calculations run through the /api/orbit, /api/geometry and link endpoints. Invalid inputs return HTTP 400, and the page handles this without crashing. |
| INF-02 | Orbital Mechanics | Altitude is calculated with Re = 6378 km rather than 6378.137 km. The difference is negligible for training, but the value should be stated. |
| INF-03 | All link modules | Each module keeps its own state. A gateway latitude changed in SCPC Forward did not change Satellite Geometry. This is correct, but it is worth stating so students are not confused. |
| INF-04 | Engineering Dashboards | The dashboard preselects the lab the student last used. This is good practice. |
| INF-05 | Orbital Mechanics, SCPC Forward | Rapid repeated input changes settled on the correct final value, with no stale or out-of-order results |
| INF-06 | Engineering Dashboards | An invalid lab state also blanks values that do not depend on the invalid input, such as path distance and G/T |
| INF-07 | Practice | There is only one exercise, with no next or randomised question. No change is recommended because the module is to be replaced. |
| INF-08 | Satellite Geometry | At 90° latitude, azimuth is correctly shown as undefined |
| INF-09 | SCPC and MC Coverage | A negative supplied G/T (−5 dB/K) is correctly accepted, which suits edge-of-coverage cases |
| INF-10 | All link modules | In component mode, the feeder loss shows only the 1.50 dB total, without the cable, filter and connector breakdown |
| INF-11 | All link modules | The Stage 2 walkthrough shows only the FSPL formula, while Stage 4 shows the full Ciso formula |
| INF-12 | All link modules | 16APSK and 32APSK are offered without any link to the required Eb/N₀ (see ENG-02) |
| INF-13 | MC Return Link | Terminal power can only be entered as operating power. There is no saturated basis with OBO. This is reasonable for a VSAT, but it is inconsistent with the forward modules. |
| INF-14 | SCPC vs Multi-Carrier | If the MC OBO is set below the SCPC OBO (for example 0 dB), "Additional satellite OBO −1.00 dB" is shown, a label that reads oddly with a negative value |

---

## F. Recommended Improvements

Priority 1 items are the conditions for a full PASS. Priority 2 items raise the training value and belong in the next release. Priority 3 items are polish.

| Priority | Recommendation | Closes |
| --- | --- | --- |
| 1 | Grey out or hide margin, C/N and Eb/N₀ when the satellite is below the horizon. Draw a blocked path as blocked, with a local horizon line. | UAT-01, UAT-02 |
| 1 | For an invalid orbit, keep the Earth and a ghost of the rejected orbit on screen, and show the perigee radius against the Earth radius | UAT-03 |
| 1 | Add validation messages to SCPC vs Multi-Carrier, and keep values that are unaffected visible | UAT-06 |
| 1 | Measure SCPC C/N in the carrier's noise bandwidth by default, or label the 36 MHz figure clearly as transponder-referenced C/N | ENG-01 |
| 1 | Link the required Eb/N₀ (or Es/N₀) to the modulation and FEC through a DVB-S2 MODCOD table, with a manual override for exercises | ENG-02 |
| 2 | Add a C/IM term to the multi-carrier total C/N₀, driven by OBO through a simple synthetic transfer curve | ENG-03 |
| 2 | State the fixed transponder operating point on the payload stage, and show in the return link how the per-carrier downlink EIRP depends on uplink drive | ENG-04 |
| 2 | Show substituted numbers in every walkthrough stage. Display Eb/N₀ in Stage 5, the system noise temperature in the payload and receive stages, and the feeder loss breakdown in component mode. | Section E, INF-10, INF-11 |
| 2 | Add the missing formulas and constants from D4 to the Formula Reference, and make the planned Engineering Calculator use the same formula set | D4 |
| 2 | Add a configurable minimum elevation (for example 5° or 10°), with a warning below it | ENG-06 |
| 2 | Add tooltips with typical ranges to the key inputs | Section E |
| 3 | Map every engine error message to the on-screen field label, in sentence case | UAT-04, UAT-05 |
| 3 | Add Reset to Satellite Geometry and to SCPC vs Multi-Carrier | UAT-07 |
| 3 | Handle bandwidth that exceeds the transponder the same way in every module, and warn when the noise bandwidth exceeds the transponder bandwidth | UAT-08, UAT-09 |
| 3 | Extend the semi-major axis range to at least 42164 km and add a GEO preset | UAT-13 |
| 3 | Fix the sidebar overflow, return Edit lab inputs to the last stage, and show the Y axis with a depth cue in the orbit view | UAT-11, UAT-14, UAT-15 |
| 3 | Relabel the SCPC Forward scenario, make the longitude labels consistent and correct the Geometry subtitle | ENG-05, UAT-12 |
| 3 | Show the comparison bars as differences, or from a stated non-zero baseline, rather than as zero-based dB lengths | Section E |

UAT-10 and INF-07 in Practice are recorded for completeness only. No further investment in the Practice module is recommended, given its planned replacement by the Engineering Calculator.

---

## G. Overall Verdict

CONDITIONAL PASS.

The application works correctly, its calculations are consistent with its own formulas, and it stayed stable throughout testing with no Critical or High defects. It should go to students only after the five Priority 1 recommendations are done. Those close the four Medium functional issues and the two modelling gaps most likely to teach a wrong lesson (ENG-01 and ENG-02). ENG-03 can wait for the next release, provided the multi-carrier modules show an on-page note that intermodulation is not included.

### Tests not performed

None of the items below is reported as PASS.

| Test | Reason |
| --- | --- |
| Independent numerical certification against an accredited link budget or orbit tool | Outside the browser-only scope. Section D confirms only that the engine is consistent with its own formulas. |
| Responsive and mobile layouts | Would have meant resizing your own browser window. Only the 967 x 727 viewport was assessed. |
| Browsers other than Chrome | Only Chrome was available |
| Keyboard-only navigation and screen reader accessibility | Not in the requested scope, so not exercised |
| Touch drag on the orbit view | No touch device was available |
| Direct testing of the Python API endpoints | Testing was restricted to the browser. I only observed the endpoint responses, including the HTTP 400 for invalid input. |
| Load, concurrency and multi-user behaviour | Single-user local instance only |
| Rapid input testing in the four link modules after SCPC Forward | Done in Orbital Mechanics and SCPC Forward only, not repeated in the other modules |

### Test housekeeping

I made no changes to the source code, repository files or GitHub, installed nothing and published nothing from the application. All modules were returned to their original examples when testing finished. Satellite Geometry and SCPC vs Multi-Carrier were restored by retyping their defaults, because neither has a reset control.

MSZ