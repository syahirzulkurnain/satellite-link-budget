# Model boundaries and known limitations — V0.6.1

| Area | Boundary |
|---|---|
| Intended use | Training and comparative exercises; no accredited validation or operational certification. |
| Link performance | Thermal noise only; no interference or intermodulation calculation, no availability guarantee. |
| Coverage | User-supplied G/T and EIRP, no coverage-map ingestion or prediction; fixed payload EIRP assumption. |
| Propagation | Free-space loss plus entered additional losses; no weather model, rain probability, terrain or horizon clearance prediction. |
| Multi-carrier | Equal-PSD sharing, not a real payload scheduling or nonlinear amplifier model. |
| Modulation | Manual required Eb/N0; no universal MODCOD threshold or modem performance database. |
| Noise | Occupied carrier bandwidth is a training estimate; measured receiver filter bandwidth may differ. |
| Geometry | Spherical Earth and equatorial satellite snapshot, not ephemeris-based tracking. |
| Orbit | Bound two-body elliptic geometry, no epoch, Earth rotation, perturbations or time propagation. ECI longitude is not geographic longitude. |
| User experience | Advanced orbital depth cues, animations and enhanced graphics are reserved for Project 02. |
| Documentation | Course-specific formula/abbreviation reconciliation pending developer feature review; no institutional endorsement. |

Never treat positive thermal margin alone as a guarantee of valid physical
visibility, transponder capacity, service availability or successful modem acquisition.
