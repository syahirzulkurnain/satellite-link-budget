# P07 — Orbital Mechanics Engine V0.3

Add a separate elliptic two-body training engine for the six Keplerian elements. It computes radius, perigee/apogee, altitude, period, speed, ECI Cartesian position, geocentric latitude and inertial longitude. It provides a closed ECI point sequence and six staged construction datasets for the future interactive visualisation.

Run from the repository root:

    python -m unittest discover -s tests -v
    python -m examples.orbit_demo
    python -m examples.validate_orbit_workbook

The final command reads the locally stored original Excel workbook (Sheet 11 V15:V25). Keep the private workbook outside the Git repository. It does not copy or modify the workbook. Reviewed case: 11/11 PASS with 1e-6 tolerance in the displayed units. Total automated tests: 59.

Units: kilometres, km/s, minutes and degrees externally; trigonometry in radians internally. Earth is a sphere; mu=398600.4418 km³/s²; Earth radius 6378 km. Only bound orbits with perigee above the model Earth are supported. Circular/equatorial singularities and undefined longitude at a pole are labelled. Curve is uniformly sampled in true anomaly, not time. Inertial coordinates cannot be interpreted as Earth-fixed longitude without epoch and Earth rotation. No SGP4, satellite tracking, perturbations or live feeds.

The staged construction establishes the chosen scale from the start, and explains physical scale in the final stage. Stage 3 marks a perigee reference even when the intermediate displayed curve is circular. The actual graphical markers, camera and animation will be built in the UI. All stages are geometric teaching snapshots, not an orbital propagation sequence.

No previous source files are replaced. The existing RF engine is unaffected. No external dependencies.
