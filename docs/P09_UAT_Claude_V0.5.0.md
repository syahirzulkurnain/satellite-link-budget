I'll reload the app to pick up V0.5.0, then work through the 29 calculators, the reference cases, the Formula Reference links, the residual fixes and the regression smoke test.

# UAT Report: Satellite Link Budget Engineering Lab V0.5.0

Test date: 20 December 2026
Build under test: http://127.0.0.1:8000. The header badge reads "Python engine · V0.5.0".
Scope: the new Engineering Calculator, the expanded Formula Reference, the residual fixes from V0.4.1 and a regression smoke test
Method: browser-only testing in Chrome with synthetic inputs. No source code or repository files were touched, nothing was installed and nothing was published.

---

## 1. Executive Summary

Overall verdict: PASS. Some Low-severity items remain open.

The Practice module has been replaced by the Engineering Calculator, which contains exactly 29 calculators in eight categories.

| Area | Result |
| --- | --- |
| Calculator defaults | Every calculator displays a default result |
| Recalculation | Every calculator recalculates as soon as an input changes, with no button press |
| Formulas and units | Each calculator shows its formula, the numbers substituted into it and the output unit |
| Reset example | Restores the original example in every calculator |
| Default values | I checked every calculator's default by hand and found no numerical error |
| Reference cases | All seven of your reference cases reproduce to the expected precision |
| Formula Reference | Lists all 29 entries. All 29 Open buttons launch the matching calculator, and each calculator's formula is identical to its reference entry. |
| Residual fixes | R-01, R-02, R-04, R-05 and N-01 are closed |
| Regression | All five link labs keep their default margins, and the other modules load and reproduce their accepted values |

The open findings are all Low and none affects a calculated value. Most concern validation messages inside the new calculators. Some messages still show internal parameter names, some use generic wording, and a few name the wrong quantity or unit. The field-specific messages added under R-01 have not yet reached the calculator. Three notation and display-precision points round out the list.

| Category | Count |
| --- | --- |
| Calculators tested | 29 of 29 |
| PASS | 23 |
| PARTIAL PASS | 6 (validation message clarity only) |
| FAIL | 0 |
| NOT TESTED | 0 |
| Reference cases verified | 7 of 7 |
| Formula Reference Open buttons verified | 29 of 29 |
| Residual items closed | 5 of 5 |
| New defects | 7, all Low |
| Browser console errors | None recorded |

I could not see the 106 automated Python tests from the browser, so I am taking their pass status as reported by you rather than as verified.

---

## 2. Results for All 29 Calculators

For every calculator I did the following:

1. Recorded the default result.
2. Doubled the first relevant input and confirmed it recalculated.
3. Entered 0, −5 and an empty value.
4. Pressed Reset example.
5. Confirmed the original result was restored exactly.

I tested additional invalid cases where the calculator called for them. "Reset OK" means the restored result matched the original character for character.

### RF & Antennas (6 of 6 present)

| # | Calculator | Default result | Change tested | Invalid input message | Reset | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Power conversion | 20 W gives 13.0103 dBW and 43.0103 dBm | 40 W gives 16.0206 dBW | 0 W and −5 W: "linear ratio must be positive". Empty: "Power must be a finite number". | OK | PARTIAL PASS (NEW-03) |
| 2 | Convert dBW to watts | 13 dBW gives 19.952623 W and 43 dBm | 26 dBW gives 398.10717 W | Empty: "Power must be a finite number". 0 and −5 dBW are correctly accepted. | OK | PASS |
| 3 | Convert dBm to watts | 43 dBm gives 13 dBW and 19.952623 W | 86 dBm gives 398107.17 W | Empty: "Power must be a finite number" | OK | PASS |
| 4 | Wavelength | 12 GHz gives 0.024982705 m | 24 GHz gives 0.012491352 m | "frequency GHz must be positive" | OK | PASS |
| 5 | Parabolic antenna gain | 1.2 m, η 0.65, 12 GHz gives 41.702967 dBi | 2.4 m gives 47.723567 dBi | "diameter must be positive". η = 1.5 or 65: "aperture efficiency must be at most 1". η = 0: "aperture efficiency must be positive". | OK | PASS |
| 6 | Approximate antenna beamwidth | 1.2 m, 11.7 GHz gives 1.4946917° | 2.4 m gives 0.74734587° | "dish diameter must be positive". Frequency 0: "frequency GHz must be positive". | OK | PASS |

Calculator 6 is labelled as a training approximation, as you specified.

### Transmit System (4 of 4 present)

| # | Calculator | Default result | Change tested | Invalid input message | Reset | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 7 | Saturated power and output back-off | 100 W, OBO 1 dB gives 19 dBW | 200 W gives 22.0103 dBW | 0 W and −5 W: "linear ratio must be positive". OBO −2: "OBO must be nonnegative". | OK | PARTIAL PASS (NEW-03) |
| 8 | Feeder loss components | 25 × 0.04 + 0.3 + 2 × 0.1 = 1.5 dB | 50 m gives 2.5 dB | "feeder length must be nonnegative", "filter loss must be nonnegative", "connector count must be an integer" (for 2.5) and "connector count must be a nonnegative integer" | OK | PASS |
| 9 | EIRP | 19 − 1.5 + 49.19 = 66.69 dBW | 38 dBW gives 85.69 dBW | Empty: "Operating power must be a finite number" | OK | PASS |
| 10 | Equal-PSD satellite power sharing | 19.083333%, −7.1934576 dB, 42.336542 dBW | Occupied bandwidth 13.74 MHz gives −4.1831577 dB | "occupied bandwidth must be positive". Occupied bandwidth 40 MHz against a 36 MHz transponder: "carrier power fraction must be at most 1". Transponder bandwidth 0: "transponder bandwidth must be positive". | OK | PASS |

### Propagation (3 of 3 present)

| # | Calculator | Default result | Change tested | Invalid input message | Reset | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 11 | Free-space path loss | 35808.9 km, 14.2 GHz gives 206.57337 dB | Distance doubled gives 212.59397 dB (+6.02 dB) | "slant range must be positive" | OK | PASS |
| 12 | Additional propagation losses | 0.5 + 2 + 0.2 + 0.3 = 3 dB | Atmospheric loss 1 dB gives 3.5 dB | "atmosphere_db must be nonnegative", "rain_db must be nonnegative", "polarisation_db must be nonnegative" and "pointing_db must be nonnegative" | OK | PARTIAL PASS (NEW-01) |
| 13 | Isotropic-equivalent received carrier | 66.69 − 206.57 − 1 = −140.88 dBW | EIRP doubled gives −74.19 dBW | Empty: "EIRP must be a finite number" | OK | PASS |

### Receiver & Noise (3 of 3 present)

| # | Calculator | Default result | Change tested | Invalid input message | Reset | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 14 | Noise figure to equivalent noise temperature | NF 1 dB gives 75.088369 K | NF 2 dB gives 169.61903 K | "noise figure must be nonnegative". Reference temperature 0: "reference temperature must be positive". | OK | PASS |
| 15 | Receiver system noise temperature | 148.95897 K, with L = 1.0715193 | TA 160 K gives 228.95897 K | "antenna temperature must be nonnegative", "feeder loss must be nonnegative", "amplifier noise temperature must be nonnegative" | OK | PASS |
| 16 | Receiver figure of merit | 45.37 − 10 log₁₀(150) = 23.609087 dB/K | Gain doubled gives 68.979087 dB/K | Tsys 0: "linear ratio must be positive" | OK | PARTIAL PASS (NEW-03) |

### Link Performance (6 of 6 present)

| # | Calculator | Default result | Change tested | Invalid input message | Reset | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 17 | C/N₀ | −140.88 + 9.56 + 228.599167 = 97.279167 dB‑Hz | Ciso changed, recalculated | Empty: "Isotropic carrier must be a finite number" | OK | PASS (see NEW-06 for the Boltzmann unit) |
| 18 | C/N | 94.79 − 10 log₁₀(6.87 × 10⁶) = 26.420433 dB | C/N₀ changed, recalculated | Bandwidth 0: "bandwidth MHz must be positive" | OK | PASS |
| 19 | Combine uplink and downlink C/N₀ | 97.27 and 98.41 give 94.792401 dB‑Hz | Uplink very high: the total converges to the downlink, 98.41 dB‑Hz | Empty: "Uplink C/N₀ must be a finite number" | OK | PASS |
| 20 | Combine C/N ratios | 28.9 and 30.04 give 26.422401 dB | Uplink high: converges to 30.03 dB | Empty: "Uplink C/N must be a finite number" | OK | PASS |
| 21 | Available Eb/N₀ | 94.79 − 10 log₁₀(8 × 10⁶) = 25.7591 dB | C/N₀ changed, recalculated | Rate 0: "rate Mbps must be positive" | OK | PASS |
| 22 | Link margin | 25.76 − 6.5 = 19.26 dB, POSITIVE | Required 30 dB gives −4.24 dB, NEGATIVE | Empty values handled | OK | PASS |

The note under calculator 22 correctly states that margin alone does not establish geometry or capacity.

### Modulation & Bandwidth (5 of 5 present)

| # | Calculator | Default result | Change tested | Invalid input message | Reset | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 23 | Bits per symbol | log₂(4) = 2 bits/symbol | M = 8 gives 3 | M = 6: "modulation order must be a power of two, at least 2". M = 2.5: "modulation order must be an integer". | OK | PASS |
| 24 | Gross coded data rate | 8/(0.75 × 0.95 × 0.98) = 11.457214 Mbps | 16 Mbps gives 22.914429 Mbps | "rate Mbps must be positive". FEC 1.2: "FEC rate must be at most 1". Control efficiency 0: "control efficiency must be positive". | OK | PASS |
| 25 | Symbol rate | 11.46/log₂(4) = 5.73 MBd | Gross rate doubled gives 11.46 MBd | "rate Mbps must be positive". M = 6 rejected. | OK | PASS |
| 26 | Occupied bandwidth | 5.73 × 1.2 = 6.876 MHz | Symbol rate doubled gives 13.752 MHz | Symbol rate 0: "rate Mbps must be positive" (wrong unit for a symbol rate). α = −0.1 and α = 1.5 rejected with clear messages. | OK | PARTIAL PASS (NEW-02) |
| 27 | Allocated bandwidth | 6.87 × 1.05 = 7.2135 MHz | Occupied bandwidth doubled gives 14.427 MHz | Occupied bandwidth 0: "rate Mbps must be positive" (wrong quantity). Guard −0.1: "guard fraction must be nonnegative". | OK | PARTIAL PASS (NEW-02) |

### Satellite Geometry (1 of 1 present)

| # | Calculator | Default result | Change tested | Invalid input message | Reset | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 28 | Satellite look angles and slant range | 35808.865 km, elevation 84.732961°, azimuth 206.59299°, Above horizon | Latitude 8° and −80° recalculated (−80° gives an elevation of 1.2957595°). Satellite at −30° gives "Blocked / at horizon". | Latitude 95: "latitude must be between -90 and 90 degrees". Longitude 400: "longitude must be in [-180, 180]". Altitude 0: "altitude must be positive". | OK | PARTIAL PASS (NEW-04) |

The substitution in calculator 28 also has a notation problem (NEW-05).

### Orbital Mechanics (1 of 1 present)

| # | Calculator | Default result | Change tested | Invalid input message | Reset | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 29 | Keplerian orbital quantities | r 10705.882 km, rp 7000 km, ra 13000 km, altitude 4327.8824 km, period 165.8669 min, speed 5.8824973 km/s, ECI −7913.7767 / −6136.8613 / 3785.101 km, latitude 20.704811°, longitude −142.20765° | a = 7000 km with e = 0.6 rejected | "perigee intersects or touches the model Earth". e = 1.2: "only bound elliptical or circular orbits … are supported". i = 200: "inclination must be in [0, 180] degrees". | OK | PASS (see INF-03) |

Category totals: RF & Antennas 6, Transmit System 4, Propagation 3, Receiver & Noise 3, Link Performance 6, Modulation & Bandwidth 5, Satellite Geometry 1, Orbital Mechanics 1. That is 29, matching the specification.

---

## 3. Independent Numerical Verification

| Case | Inputs | Expected | Displayed | Independent check | Result |
| --- | --- | --- | --- | --- | --- |
| 1a. Power conversion | 20 W | 13.0103 dBW, 43.0103 dBm | 13.0103 dBW, 43.0103 dBm | 10 log₁₀ 20 = 13.0103 | PASS |
| 1b. Power conversion | 1 W | 0 dBW | 0 dBW, 30 dBm | 10 log₁₀ 1 = 0 | PASS |
| 2a. Antenna gain | 12 GHz, 1.2 m, η 0.65 | about 41.703 dBi | 41.702967 dBi | λ = 0.0249827 m, so π × 1.2/λ = 150.90. Squared and × 0.65 gives 14801, and 10 log gives 41.703. | PASS |
| 2b. Antenna gain | 2.4 m | about 47.724 dBi | 47.723567 dBi | +20 log₁₀ 2 = +6.0206 dB | PASS |
| 3. Feeder loss | 25 m × 0.04 + 0.3 + 2 × 0.1 | 1.5 dB | 1.5 dB | 1.0 + 0.3 + 0.2 = 1.5 | PASS |
| 4. EIRP | 19 dBW, 1.5 dB, 49.19 dBi | 66.69 dBW | 66.69 dBW | 19 − 1.5 + 49.19 = 66.69 | PASS |
| 5. Combined C/N₀ | 100 and 100 dB‑Hz | 96.9897 dB‑Hz | 96.9897 dB‑Hz | 100 − 10 log₁₀ 2 = 96.9897 | PASS |
| 6. Satellite geometry | 4°N, 102°E, satellite 100°E, 35786 km | 35808.9 km, 84.73°, 206.59° | 35808.865 km, 84.732961°, 206.59299° | γ = 4.4714°. E = −1471.50, N = −2939.42, U = 35657.67 km, which gives 84.733° and 206.593°. | PASS |
| 7. Orbital mechanics | a 10000 km, e 0.3, i 45°, Ω 60°, ω 30°, ν 120° | Values of the accepted Orbital Mechanics module | All eleven values agree with the module after rounding (altitude 4327.9 km, period 165.9 min, speed 5.88 km/s, ECI −7913.8 / −6136.9 / 3785.1 km, 20.70°, −142.21°) | Re = 6378 km, μ = 398600.4418 km³/s², vis-viva and perifocal to ECI rotation | PASS |

I also cross-checked two calculators against the link labs:

- Calculator 15 gives a system noise temperature of 148.96 K, referred to the antenna input. With an antenna gain of 45.37 dBi that gives a G/T of 23.64 dB/K. This matches the G/T of the remote terminal in the SCPC lab when its receiver noise input is set to Antenna / feeder / LNA.
- Calculator 10 gives a carrier EIRP of 42.34 dBW. This matches the per-carrier EIRP in the Multi-Carrier Forward lab.

The checks above confirm the engine is consistent with standard formulas. They are not a certification against an accredited link budget tool.

---

## 4. Formula Reference Results

| Test | Expected behaviour | Actual behaviour | Result |
| --- | --- | --- | --- |
| All 29 calculators represented | 29 entries in the same eight categories | 29 entries, each with Quantity / formula, Output units and an Open button, grouped by the same eight categories | PASS |
| Open buttons | Each launches the matching calculator | All 29 checked one by one. Each opens the Engineering Calculator with the correct category and calculation selected. | PASS |
| Reference against calculator formula | Identical equations | Every formula line in each calculator was found word for word in its reference entry, with no differences across all 29 | PASS |
| Units | Output units stated for every quantity | Stated for every output | PASS |
| Notation and variable names | Unambiguous and consistent | Mostly clear, but there are two Low notation issues (NEW-05, NEW-06) | PARTIAL PASS |
| Reference against numerical substitution | Substitution follows the equation | Consistent in all 29. Two display issues: unbracketed negative squares (NEW-05) and excess precision in substituted intermediates (NEW-07). | PASS |
| Modelling notes | Assumptions disclosed | Clear notes throughout. HPBW is marked as a training approximation. The required Eb/N₀ is marked as supplied from MODCOD data. Intermodulation is excluded. The reference plane for Tsys and G/T, the Re and μ values, and the snapshot nature of the geometry are all stated. | PASS |

Overall result for the Formula Reference: PASS. Notation observations are open at Low severity.

---

## 5. Previous Issue Closure

| Issue ID | Expected behaviour | Actual behaviour | Result |
| --- | --- | --- | --- |
| R-01 | Field-specific latitude, longitude and altitude range messages | In Satellite Geometry, SCPC Forward and MC Return the messages name the field and role. Examples: "Earth station / gateway latitude must be between -90 and 90 degrees", "Terminal latitude …", "Satellite longitude must be between -180 and 180 degrees", "Terminal longitude …" and "Altitude (km) must be greater than zero". | PASS in the labs (the calculator still uses generic messages, see NEW-04) |
| R-02 | Low-elevation warning in Satellite Geometry at a latitude of −80° | Elevation 1.30°, Above horizon, with "Low elevation (below 5° training advisory). Check local clearance and propagation separately." shown below the results | PASS |
| R-04 | Practice replaced by the Engineering Calculator | Practice is gone from navigation. Engineering Calculator now sits under the new Engineering Tools heading. | PASS |
| R-05 | Formula Reference expanded | Expanded from 14 to 29 entries. The orbit, geometry, noise temperature, symbol rate, Ciso and allocated bandwidth formulas missing in V0.4 are now present. | PASS |
| N-01 | Warning in the comparison when the custom SCPC noise bandwidth (50 MHz) exceeds the 36 MHz transponder | "SCPC receiver noise bandwidth exceeds transponder bandwidth. Confirm the receiver filter reference." The C/N difference is correctly suppressed. | PASS |

### Regression smoke test

| Item | Expected | Actual | Result |
| --- | --- | --- | --- |
| SCPC Forward margin | 19.26 dB | 19.26 dB | PASS |
| SCPC Coverage margin | 18.73 dB | 18.73 dB | PASS |
| Multi-Carrier Forward margin | 12.18 dB | 12.18 dB | PASS |
| Multi-Carrier Coverage margin | 10.83 dB | 10.83 dB | PASS |
| Multi-Carrier Return margin | 10.54 dB | 10.54 dB | PASS |
| Orbital Mechanics | Loads with accepted defaults | 7000 / 13000 km, 4327.9 km, 165.9 min, 5.88 km/s, ECI and angles unchanged | PASS |
| Satellite Geometry | Loads with accepted defaults | 35808.9 km, 84.73° | PASS |
| SCPC vs Multi-Carrier | Loads and compares | Margins 19.26 and 12.18 dB, difference −7.08 dB | PASS |
| Engineering Dashboards | All five scenarios load | 19.26, 18.73, 12.18, 10.83 and 10.54 dB | PASS |

R-03 (the orbit view's Y axis and depth cue) was outside the scope of this test and was not retested.

---

## 6. Newly Introduced Defects

All seven are Low functional or notation defects in the new Engineering Calculator and Formula Reference. None affects a calculated value or any of the scope restrictions you listed.

### NEW-01: Internal parameter names in validation messages

| Field | Detail |
| --- | --- |
| Location | Calculator 12, Additional propagation losses |
| Steps to reproduce | Enter −1 for atmospheric, rain, polarisation or pointing loss in turn |
| Expected behaviour | Messages name the on-screen field, for example "Rain loss (dB) must be zero or greater" |
| Actual behaviour | "atmosphere_db must be nonnegative", "rain_db must be nonnegative", "polarisation_db must be nonnegative" and "pointing_db must be nonnegative" |
| Severity | Low |

### NEW-02: Validation message names the wrong quantity or unit

| Field | Detail |
| --- | --- |
| Location | Calculators 26 (Occupied bandwidth) and 27 (Allocated bandwidth) |
| Steps to reproduce | Enter 0 for the symbol rate in calculator 26, then 0 for the occupied bandwidth in calculator 27 |
| Expected behaviour | "Symbol rate (MBaud) must be greater than zero" and "Occupied bandwidth (MHz) must be greater than zero" |
| Actual behaviour | Both show "rate Mbps must be positive" |
| Severity | Low |

### NEW-03: Generic message for zero or negative linear inputs

| Field | Detail |
| --- | --- |
| Location | Calculators 1 (Power conversion), 7 (Saturated power and OBO) and 16 (Receiver figure of merit) |
| Steps to reproduce | Enter 0 or −5 W for power, or 0 K for Tsys |
| Expected behaviour | Field-specific messages, as the link labs have given since V0.4.1 ("Transmit power must be greater than 0 W") |
| Actual behaviour | "linear ratio must be positive" |
| Severity | Low |

### NEW-04: The R-01 messages were not carried into the calculator

| Field | Detail |
| --- | --- |
| Location | Calculator 28, Satellite look angles and slant range |
| Steps to reproduce | Enter latitude 95, longitude 400 or altitude 0 |
| Expected behaviour | The same field-specific messages as the Satellite Geometry module |
| Actual behaviour | "latitude must be between -90 and 90 degrees", "longitude must be in [-180, 180]" and "altitude must be positive". The longitude message does not say whether the station or the satellite longitude is wrong. |
| Severity | Low |

### NEW-05: Negative values squared without brackets

| Field | Detail |
| --- | --- |
| Location | Calculator 28, elevation substitution |
| Steps to reproduce | Default geometry example, look at the Elevation row |
| Expected behaviour | √((−1471.50)² + (−2939.42)²) |
| Actual behaviour | "√(-1471.50238² + -2939.42025²)". By normal convention this reads as −(1471.5²), so a student may evaluate it wrongly, although the engine's result is correct. |
| Severity | Low |

### NEW-06: Symbol clash and unit label

| Field | Detail |
| --- | --- |
| Location | Formula Reference and calculators 17, 25 and 28 |
| Steps to reproduce | Read the reference entries for Symbol rate, Satellite look angles and C/N₀ |
| Expected behaviour | A unique symbol for each quantity, and the Boltzmann term in dBW/K/Hz |
| Actual behaviour | Rs is used both for the symbol rate (Rs = Rgross/log₂M) and for the satellite orbital radius (Rs = Re + h). The Boltzmann term 228.599 is labelled "dB". |
| Severity | Low |

### NEW-07: Too many digits in substituted values and some results

| Field | Detail |
| --- | --- |
| Location | Several calculators, including 1, 6, 10 and 15 |
| Steps to reproduce | Change the power in calculator 1 to 40 W, or open calculator 6 or 10 at their defaults |
| Expected behaviour | Substituted values rounded consistently with the displayed results, and the approximate HPBW shown to sensible precision |
| Actual behaviour | Substitutions show unrounded intermediates such as "16.0205999 + 30" and "49.53 + (−7.19345764)". The HPBW result is shown as 1.4946917°, which is false precision for a formula you defined as approximate. |
| Severity | Low |

### Informational notes (not defects)

| ID | Observation |
| --- | --- |
| INF-01 | Calculator 28 labels the first row "Absolute wrapped longitude difference" and shows 2°, while the next row uses the signed value cos(−2°). The cosine is unaffected, but the label could mislead. |
| INF-02 | The Visibility row in calculator 28 shows the rule "Elevation > 0°" rather than the evaluated comparison, for example "−47.72° > 0°, false" |
| INF-03 | Calculator 29 rejects an Earth-intersecting orbit with a one-line message only. The Orbital Mechanics module gives the rejected perigee radius and the required semi-major axis, and the calculator could reuse that guidance. The e = 1.2 message also prints "<=" in plain text rather than "≤". |
| INF-04 | Calculators 2 and 3 correctly accept 0 and negative dB values. This is right because those are valid powers below 1 W, and it is recorded so it is not mistaken for missing validation. |

### Deferred enhancements (not acceptance conditions)

The following are recorded only so they are not mistaken for defects, in line with the frozen V1.0 scope: advanced animation and graphics, MODCOD lookup (the required Eb/N₀ stays a manual threshold), intermodulation modelling, 3D simulation, major UI redesign, branding (P10) and exact beamwidth modelling (HPBW stays a training approximation).

---

## 7. Overall Verdict

PASS.

The Engineering Calculator is complete, with all 29 calculators in the eight specified categories, and it works correctly. All seven reference cases reproduce exactly, and every default was verified by hand. The Formula Reference is expanded, every Open button works and its equations match the calculators exactly. All five residual items from V0.4.1 are closed, and the regression smoke test found no change to any previously accepted value.

The seven new defects are Low, concern messages, notation and display precision only, and do not block acceptance. A small maintenance pass would close them together. Most of the fixes amount to bringing the calculator's validation messages up to the field-specific standard the labs reached in V0.4.1.

### Test limitations

| Not covered | Reason |
| --- | --- |
| The 106 automated Python tests | Not visible from the browser. Taken as reported. |
| R-03 (orbit view depth cue) | Outside the stated scope for V0.5.0 |
| Narrower viewports, mobile, other browsers and accessibility | Outside the targeted scope. The browser window in this session was 1054 x 727 px. |
| Independent certification against an accredited tool | Outside browser-only scope |

### Housekeeping

These were all confirmed back on their default examples before handover:

- every calculator, ending on its initial selection of RF & antennas, Parabolic antenna gain
- Satellite Geometry
- the five link labs
- the comparison controls
- the dashboard scenario

The browser console recorded no errors during the session. Nothing was modified, installed or published.

MSZ