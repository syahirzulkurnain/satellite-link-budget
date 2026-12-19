# Project 01 release checklist

Target: SatLink Lab V1.0, offline Windows application.

## P11 — Acceptance & documentation
- [x] P09 low-severity maintenance changes implemented and regression-tested.
- [x] Draft public README, user guide, technical overview and validation summary.
- [ ] Review/merge README draft into repository root README (links are root-relative).
- [ ] Windows Python test suite and targeted browser check.
- [ ] Owner reviews feature outputs, equations, units and terminology; resolve material findings.
- [ ] Confirm no unwanted content or unsupported accuracy claims.

## P12 — Portable package
- [ ] Build supported Windows launch package with local branding and icon.
- [ ] Make start/stop simple; no dependency on a VPS or third-party CDN.
- [ ] Preserve loopback-only service and packaged resource paths.
- [ ] Test from an extracted folder with spaces and non-admin account.
- [ ] Record package contents, dependencies and supported Windows environment.

## P13 — Offline acceptance
- [ ] Try on another Windows PC, preferably without Python or developer tools.
- [ ] Disconnect network; confirm startup, all labs, calculators and branding.
- [ ] Confirm proper shutdown, repeat launch and readable instructions.
- [ ] Record user acceptance, version and archive checksum.

## P14 — GitHub release
- [ ] Audit tracked files AND repository history for private course materials,
  operational data, local paths, credentials, personal data and authorised assets.
- [ ] Confirm distribution rights, acknowledgements and final licence; MIT is a candidate.
- [ ] Finalise V1.0 documentation and changelog; prepare clean portable archive,
  checksum and release notes; test exact tagged contents.
- [ ] Confirm owner approval before changing repository visibility or publishing.
- [ ] Test download and run instructions from the intended recipient viewpoint.

Project 02: enhanced visualisation, animation and a distinct advanced interface.
Do not expand Project 01's scope to include these items.
