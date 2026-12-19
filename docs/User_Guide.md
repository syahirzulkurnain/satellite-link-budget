# SatLink Lab — User Guide

Version 1.0.0 | Muhammad Syahir Zulkurnain

## 1. Start and stop

**Windows portable:** Extract the entire downloaded Windows x64 ZIP.
Double-click SatLinkLab.exe, keeping its _internal folder beside the executable.
The default browser should open automatically. Keep the console open; press
Ctrl+C when finished. No separate Python installation is needed for the package.

**Source (Windows, Linux or macOS):** With a suitable Python 3 interpreter installed,
open a terminal in the repository and run:

```powershell
python launcher.py
```

On Linux/macOS use python3 launcher.py. The launcher prints the local address
and opens your browser. If the usual port is unavailable it tries an OS-assigned
port. If the browser does not open automatically, copy the printed address
into your browser. Do not open web/index.html directly. Use Ctrl+C to stop.
Internet is not required during normal operation. The Windows x64 preview was
tested on the developer's PC; clean-PC and macOS acceptance remain pending.

## 2. Orbital labs

**Orbital Mechanics:** Start with the default example. Select construction
stages, change the six Keplerian elements and drag the plot to rotate the
view. Observe the radius, perigee, apogee, altitude, period, speed and ECI
coordinates. GEO example provides a circular equatorial training preset.
Inertial longitude is not Earth-fixed longitude. A red dashed rejected
ellipse intersects the model Earth and is not a physical orbit.

**Satellite Geometry:** Enter station latitude and longitude, satellite
longitude and altitude. Longitude is east-positive; use negative values
for west. Observe range, elevation, azimuth and visibility. The red
blocked path means the station cannot see the satellite in this model.
Reset example restores the synthetic starting values.

## 3. Link budget labs

Choose SCPC Forward Link for a single-carrier exercise. SCPC Coverage Inputs
uses supplied satellite G/T and EIRP. Multi-Carrier Forward Link introduces
equal-PSD power sharing. Multi-Carrier Coverage Inputs combines shared
power with supplied coverage values. Multi-Carrier Return Link reverses
the roles of terminal and gateway, using supplied coverage inputs.

Work through the five stages using the stage buttons:
1. Transmit: enter power, OBO (if saturated), dish size, efficiency and feeder loss.
2. Uplink propagation: set station and satellite location and additional losses.
3. Satellite payload: specify receive performance and transmit EIRP or coverage data.
4. Downlink propagation: set receiving location, frequency and losses.
5. Receive and modem: set antenna, noise temperature, net rate, modulation,
   coding/framing, roll-off, guard and required Eb/N0.

Choose a consistent reference plane and power basis. Do not subtract output
back-off twice. Use the occupied-carrier noise bandwidth estimate, transponder
bandwidth, or an explicit receiver noise bandwidth as appropriate. Required Eb/N0
is a manual input, not an automatic MODCOD threshold.

Read the end-to-end results and status. A blocked path, invalid input or
bandwidth capacity failure prevents a valid link assessment. Positive thermal
margin is not a guarantee of operational availability. Reset example returns
the selected lab to its defaults.

## 4. Engineering tools

**SCPC vs Multi-Carrier:** compares a common hardware scenario. Modify
multi-carrier OBO and SCPC noise-bandwidth reference. Only compare C/N
values with an equal reference bandwidth.

**Engineering Dashboards:** select a scenario to review current uplink,
downlink, bandwidth and combined performance.

**Formula Reference:** browse equations, units and model notes. Use Open
to navigate directly to the corresponding calculator.

**Engineering Calculator:** select a category and calculation, enter the values
in the indicated units and read the live equation, numerical substitution and
result. Reset example restores the current calculator. Values in fractions
are not percentages. Results are displayed rounded; the Python engine retains
numeric precision. Invalid input displays a warning rather than a result.
Inputs are held for the active browser session; keep any required exercise
notes separately.

## 5. Try a short exercise

1. Select Parabolic antenna gain. At 12 GHz, 1.2 m and efficiency 0.65,
   expect about 41.70 dBi.
2. Change diameter to 2.4 m; gain increases by about 6.02 dB.
3. Try the approximate antenna beamwidth calculator. With 1.2 m and
   11.7 GHz, HPBW is about 1.49 degrees using the training approximation.
4. In SCPC Forward Link, change antenna size and observe the thermal margin.
5. Use Satellite Geometry with a sufficiently distant satellite longitude
   to observe the blocked-path warning. Reset after testing.

See the model limitations and validation summary before interpreting results.
