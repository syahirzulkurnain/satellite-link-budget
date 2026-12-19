# P03 — Engineering Baseline & Formula Register V1.0
Satellite Link Budget Engineering Lab | 20 December 2026

Status: Numerical reproduction complete for the reviewed worksheets; technical modelling choices and release cases pending approval.

## 1. Reference hierarchy

The updated Excel Playbook (Satellite Link Budget Playbook - Mej Syahir.xlsx) is the private compatibility reference. Training Day 1–3 defines the learning progression. The released app will use originally authored explanations, approved synthetic examples and documented engineering assumptions. This register must be reviewed for publication before any public release.

## 2. Modes and sources

| Mode | Source sheet | Direction | Satellite G/T | Satellite EIRP |
|---|---|---|---|---|
| SCPC hardware | 04 | Gateway → terminal | Calculated | Calculated, full transponder |
| SCPC coverage | 05 | Gateway → terminal | Supplied input | Supplied full-transponder input |
| Multi-carrier hardware | 06 | Gateway → terminal | Calculated | Full transponder minus power-share reduction |
| Multi-carrier coverage | 07 | Gateway → terminal | Supplied input | Supplied EIRP with explicitly defined OBO reference and power share |
| MC return link | 08 | Terminal → gateway | Supplied at transmitting site | Supplied at receiving site, explicit OBO and power share |

For coverage modes, ask the learner to enter G/T for the **uplink transmitting location** and satellite EIRP for the **downlink receiving location**. Coverage-data input is not automatic map digitisation or footprint modelling.

Return link source uses an already-linear operating HPA power and direct feeder loss; its nominal OBO and feeder-component fields are reference-only. Do not silently reuse them as active inputs.

## 3. Staged calculation and input ownership

1. Geometry: satellite longitude, orbital altitude, Earth-radius assumption, endpoint coordinates; independent paths.
2. Transmit: power input mode (saturated or operating), OBO, feeder loss mode (components or direct), frequency, antenna size and efficiency.
3. Propagation: FSPL, atmosphere, rain, polarisation and pointing loss, independently for each leg.
4. Satellite receive: calculated G/T using coherent reference plane, or operator-specified G/T.
5. Satellite retransmit: calculated or specified satellite EIRP, transponder loading, carrier power fraction, OBO reference.
6. Ground receive: receive gain and noise-temperature model or optional specified G/T.
7. Modem: net rate, modulation order, FEC, control and framing efficiency, roll-off, guard fraction, bandwidths.
8. Link result: C/N₀ up/down/total, C/N using identified noise bandwidth, Eb/N₀, required threshold and margin.

Normalize frequencies to Hz, rates to bit/s, bandwidths to Hz, distances to m for RF equations, temperatures to K, all losses to nonnegative dB unless explicitly a signed adjustment. Display GHz, MHz, Mbps, km or MBaud as appropriate; round only for presentation.

## 4. Formula register

Notation: log = base-10 logarithm except log₂; G in dBi, P and EIRP in dBW, T in kelvin. Excel refs refer to worksheet names by their numeric prefix. Some formulas are proposed improvements, not existing exact workbook logic.

| ID | Quantity / function | Equation or rule | Excel trace |
|---|---|---|---|
| GEO-01 | Longitude difference | wrapped angular difference Δλ | 04 C51/C94; 05 C50/C93; 06–08 C50/C97 |
| GEO-02 | Central angle | γ = acos(cos φ cos Δλ), spherical GEO | 04 C52/C95; 05 C51/C94; 06–08 C51/C98 |
| GEO-03 | Slant range | d = sqrt(Rs² + Re² − 2Rs Re cos γ), Rs = Re + h | 04 C53/C96; 05 C52/C95; 06–08 C52/C99 |
| GEO-04 | Elevation, azimuth, visibility | GEO look angles from station–satellite vector; reject below horizon, identify singular azimuth | Day 1 pp. 24–26; proposed addition |
| RF-01 | Power conversion | P_dBW = 10 log(P_W); P_dBm = P_dBW + 30 | 04 C34; 05–08 C33 |
| RF-02 | Operating transmit power | P_sat,dBW − OBO, or direct P_operating,dBW | same; 08 C33 uses operating power |
| RF-03 | Feeder loss | length × loss rate + filters + connectors, or direct given loss | 04 C40; 05–07 C39; 08 C39 direct |
| RF-04 | Wavelength | λ = c/f | 04 C43/C88; 05–08 C42/C87 |
| RF-05 | Parabolic gain | G = 10 log[η(πD/λ)²] | 04 C46/C109; 05 C45/C108; 06–08 C45/C112 |
| RF-06 | EIRP | P_operating − L_feeder + G_tx | 04 C47/C90; 05–08 C46; 06 C89 |
| PROP-01 | FSPL | 20 log(4πd/λ) | 04 C54/C97; 05 C53/C96; 06–08 C53/C100 |
| PROP-02 | Other losses | L_atm + L_rain + L_pol + L_point | 04 C59/C102; 05 C58/C101; 06–08 C58/C105 |
| PROP-03 | Isotropic equivalent carrier | C_iso = EIRP − FSPL − L_other | 04 C60/C103; 05 C59/C102; 06–08 C59/C106 |
| RX-01 | NF to noise temp | T_e = T_ref(10^(NF/10) − 1) | 10 row 20 |
| RX-02 | Satellite system T, after feeder | T_A/L + T_phys(1−1/L) + T_LNA, L = 10^(L_feed/10) | 04 C68; 05–08 C67 |
| RX-03 | Satellite G/T | G_rx at same plane − 10 log(T_sys) or supplied G/T | 04 C70; 06 C69 calculated; 05/07/08 C69 supplied |
| RX-04 | Ground receiver T | T_A + T_feeder + T_LNB only if referred to common plane | 04 C113; 05 C112; 06–08 C116 |
| RX-05 | Ground receiver G/T | G_rx − 10 log(T_sys), coherent reference plane | 04 C114; 05 C113; 06–08 C117 |
| MC-01 | Power sharing | 10 log(p_fraction); workbook assumes p_fraction = B_occ/B_TP | 06–08 C92 |
| MC-02 | Per-carrier EIRP | EIRP_operating,total + signed share adjustment | 06–08 C93; apply OBO once |
| LINK-01 | Boltzmann term | −10 log(k) | 04 C72; 05–08 C71 |
| LINK-02 | C/N₀ per leg | C_iso + G/T − 10 log(k) | 04 C75/C115; 05 C74/C114; 06–08 C74/C118 |
| LINK-03 | C/N per leg | C/N₀ − 10 log(B_noise) | 04 C76/C116; 05 C75/C115; 06–08 C75/C119 |
| LINK-04 | Total C/N₀ | −10 log(10^(−CN0_up/10)+10^(−CN0_dn/10)); equivalent to combining C/N using same B_noise | 04 C120/C121; 05 C119/C120; 06–08 C123/C124 |
| MODEM-01 | Bits/symbol | log₂(M) | 04 C126; 05 C125; 06–08 C129 |
| MODEM-02 | Gross rate | R_net/(η_ctrl R_fec η_frame) | 04 C131; 05 C130; 06–08 C134 |
| MODEM-03 | Symbol rate | R_gross / bits_per_symbol | 04 C132; 05 C131; 06–08 C135 |
| MODEM-04 | Occupied BW | R_symbol(1+rolloff) | 04 C133; 05 C132; 06–08 C136 |
| MODEM-05 | Allocated BW | B_occ(1+guard_fraction) | 04 C134; 05 C133; 06–08 C137 |
| PERF-01 | Available Eb/N₀ | CN0_total − 10 log(R_net) | 04 C138; 05 C137; 06–08 C141 |
| PERF-02 | Link margin | EbNo_available − EbNo_required (including only documented implementation allocation) | 04 C142; 05 C141; 06–08 C145 |
| PERF-03 | Verdict | margin > 0: LINK WORKS; =0: AT THRESHOLD; <0: LINK FAILS; separate capacity and geometry checks | each sheet F26; proposed validation flags |

The term C_iso is not actual RF power at the receive flange before gain: actual receiver-input carrier power requires receive antenna gain and relevant feeder losses at the defined plane. Retain its workbook calculation while relabelling it for teaching clarity.

## 5. Orbital lab formula register

Use elliptic two-body geometry, not live orbit determination. Inputs: semi-major axis a, eccentricity e, inclination i, RAAN Ω, argument of perigee ω, true anomaly ν. Radians internally. Orbit cannot intersect the model Earth for a valid Earth-orbit example.

| ID | Quantity | Equation | Excel reference (sheet 11) |
|---|---|---|---|
| ORB-01 | Radius at anomaly | r=a(1−e²)/(1+e cos ν) | V15 |
| ORB-02 | Perigee/apogee | r_p=a(1−e), r_a=a(1+e) | V16:V17 |
| ORB-03 | Altitude | r−Re | V18 |
| ORB-04 | Period | 2π sqrt(a³/μ), convert seconds to minutes for display | V19 |
| ORB-05 | Speed | sqrt(μ(2/r−1/a)) | V20 |
| ORB-06 | ECI position | u=ω+ν; x=r(cosΩ cosu−sinΩ sinu cosi); y=r(sinΩ cosu+cosΩ sinu cosi); z=r sinu sini | V21:V23 |
| ORB-07 | Geocentric latitude | asin(z/r) | V24 |
| ORB-08 | Inertial azimuth/longitude | atan2(y,x); not Earth-fixed longitude without epoch/rotation transform | V25 |

Visual construction: show initial equatorial reference, RAAN, tilted plane, perigee orientation, eccentric shape, true anomaly position and final scale. Preserve the distinction between orbit orientation and viewing camera. Circular/equatorial orbits have degenerate classical element interpretations; label these clearly.

## 6. Numerical verification performed

Independent Python equations applied to workbook input cells, then compared against stored Excel numerical values (not Excel-native recalculation). Per-cell absolute tolerance 1e-8 for reproduced numerical results.

| Sheet | Number of results checked | Mismatches |
|---|---:|---:|
| 04 SCPC | 41 | 0 |
| 05 SCPC Coverage | 39 | 0 |
| 06 Multi-Carrier | 45 | 0 |
| 07 MC Coverage | 43 | 0 |
| 08 MC Return Link | 43 | 0 |
| 11 Orbital Elements, V15:V25 | 11 | 0 |
| Total | 222 | 0 |

Selected private reference outputs, rounded for display:

| Mode | CN0 up | CN0 dn | CN0 total | CN total | EbN0 | Margin |
|---|---:|---:|---:|---:|---:|---:|
| SCPC | 102.18 | 106.00 | 100.67 | 25.11 | 30.16 | 23.66 |
| SCPC coverage | 101.70 | 104.50 | 99.87 | 24.30 | 29.36 | 22.86 |
| MC | 102.18 | 97.29 | 96.07 | 26.21 | 25.56 | 19.06 |
| MC coverage | 101.70 | 94.79 | 93.98 | 24.13 | 23.47 | 16.97 |
| MC return | 99.05 | 101.91 | 97.24 | 27.38 | 26.72 | 20.22 |

CN0 in dB-Hz; CN, EbN0 and margin in dB. All five cases reproduce 9.667025 MHz occupied and 10.150376 MHz allocated bandwidth. SCPC scenario uses its separately specified 36 MHz noise reference; MC uses occupied BW. Dashboard headline formulas link to sheets 04, 06 and 07 as expected. Comparison sheet 09 links to sheets 04 and 06; static text needs updating. Orbital numeric outputs checked, not all chart helper cells/visuals. Cached #N/A values exist in orbital chart helper ranges; their intended plot-separator role should be verified during orbital implementation.

## 7. Proposed engineering decisions before implementation

| ID | Decision | Recommended implementation |
|---|---|---|
| D01 | Physical constants | One named exact-SI default for engine; separate workbook-compatibility constants for reference tests |
| D02 | Bandwidth | Distinguish transponder, occupied, allocated and noise bandwidth. Preserve training scenario 36 MHz vs occupied BW; report allocation/slot overruns separately |
| D03 | Receiver reference plane | Antenna-input equivalent noise temperature T_A + (L−1)T_phys + L T_LNA, G antenna; equivalent to post-feeder temperature with feeder-adjusted gain. Ground simplified mode only with common-plane contributions; specified G/T bypasses calculation |
| D04 | Satellite EIRP from map | User explicitly selects saturated/reference versus operating EIRP; apply OBO once only; validate coverage reference assumptions |
| D05 | Return transmit chain | Expose operating-power and direct feeder-loss inputs; mark saturated power and component loss fields inactive in that mode |
| D06 | MC power fraction | Default teaching scenario uses proportional occupied-bandwidth share and equal power spectral density assumption; no automatic claim that real carriers share equally |
| D07 | Link verdict | Separate calculated thermal margin, bandwidth fit and geometry visibility; use explicit required threshold. Positive margin is not a guarantee of availability |
| D08 | Scope | Simplified bent-pipe thermal noise model; ignore transponder transfer function, interference and nonlinear noise unless separately modelled |
| D09 | Orbital validation | Elliptic, bound orbit; perigee above model Earth surface; handle angle singularities and ECI vs Earth-fixed distinction |

These decisions require owner review before the engineering baseline is declared validated. The original workbook remains unchanged.

## 8. Acceptance test plan for implementation

- Reproduce private workbook reference cases using its constants and stated modelling assumptions, ±0.01 dB for reported RF results, with separate tolerances for distances/rates.
- Independently test unit conversions: 1 W = 0 dBW; 1 mW = 0 dBm; doubling power adds about 3.0103 dB.
- Doubling dish diameter at unchanged efficiency/frequency increases gain by about 6.0206 dB.
- Increasing one path loss by x dB lowers that leg's C/N₀ by x dB, ceteris paribus.
- Verify reciprocal combination when leg C/N values match (combined is 3.0103 dB lower).
- Verify bandwidth-reference-only change does not change C/N₀ or Eb/N₀ when rate and carrier power unchanged.
- Check carrier power fraction 1 produces zero sharing adjustment; reject fractions outside (0,1].
- Verify no double OBO for operating HPA/EIRP and no double-counting feeder loss with specified G/T.
- Swap transmitting/receiving roles and map reference locations for return link; use correct independent geometry.
- Validate M, efficiency, coding rate, bandwidth, positive power/frequency/temp/bitrate, finite numeric bounds, and visibility/capacity flags.
- Circular orbit and rotated ellipse cases; verify position norm equals r, period invariant under orientation changes, below-surface perigee rejected.
- Verify dashboard inputs and all headline metrics update from the active case.
- Build original synthetic practice cases for release; obtain approval for any real-world training parameters.

## 9. Phase gate

P03 numerical compatibility review complete. Next: owner reviews D01–D09; then establish approved engineering-mode reference cases and application architecture. This document does not change the workbook or repository and is not a claim of production-grade link planning validation.

