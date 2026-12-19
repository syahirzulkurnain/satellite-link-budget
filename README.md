![SatLink Lab — Satellite Communications Engineering Laboratory](assets/branding/github-banner.png)

# SatLink Lab

**Satellite Communications Engineering Laboratory**  
*From Orbital Mechanics to End-to-End Link Performance*

**Version 1.0.0** · Offline training · MIT-licensed original software

Developed by **Muhammad Syahir Zulkurnain**.

SatLink Lab is an interactive, offline educational application for satellite
communications engineering. It connects orbital geometry, RF fundamentals,
modem parameters and end-to-end link performance through guided labs,
transparent numerical substitutions and reusable calculators.

## Features

| Module | Capabilities |
|---|---|
| Orbital Mechanics | Six Keplerian elements, staged orbital construction, ECI coordinates |
| Satellite Geometry | Look angles, slant range, elevation and visibility |
| Link Budget Labs | SCPC forward, coverage inputs, multi-carrier forward, coverage inputs and return link |
| Engineering Tools | Comparison, dashboards, 29 calculators and Formula Reference |

## Quick start

### Windows (portable x64)

1. Open [GitHub Releases](https://github.com/syahirzulkurnain/satellite-link-budget/releases).
2. Download the versioned Windows x64 ZIP.
3. Extract the entire ZIP and double-click `SatLinkLab.exe`.
4. Keep the console open while using the application; press Ctrl+C to stop.

No separate Python installation is needed to run the portable package. A local
browser is required. If the browser does not open automatically, enter the
local address printed by the launcher. The executable is unsigned; follow
your organisation's software execution policy.

### Windows, Linux and macOS (run from source)

Install Git and a compatible Python 3 interpreter (development testing used
Python 3.14.3 on Windows). Clone the repository:

```bash
git clone https://github.com/syahirzulkurnain/satellite-link-budget.git
cd satellite-link-budget
```

Windows:

```powershell
python launcher.py
```

Linux and macOS:

```bash
python3 launcher.py
```

The launcher starts a loopback-only server and opens the default browser.
No external runtime Python dependencies are used. If the default port is
unavailable, the launcher prints an alternative local address. Press Ctrl+C
to stop. Do not open the HTML file directly.

Windows source operation, Windows x64 portable preview and Linux source tests
have been exercised during development. Independent clean-PC and macOS
acceptance have not been completed; compatibility is not guaranteed.

## Documentation

- [User guide](docs/User_Guide.md) · [PDF](docs/SatLink_Lab_User_Guide_V1.0.0.pdf)
- [Technical overview](docs/TECHNICAL_OVERVIEW.md)
- [Validation summary](docs/VALIDATION_SUMMARY.md)
- [Known limitations](docs/KNOWN_LIMITATIONS.md)
- [Changelog](CHANGELOG.md)

## Development

```bash
python -m unittest discover -s tests -v
python launcher.py --self-test
```

Use `python3` where needed. Windows developers can build a versioned portable
ZIP with `python -m pip install --only-binary=:all: -r packaging/requirements-build.txt`
and `python packaging/build_windows.py`. The output is outside the repository.

## Engineering scope and validation

Selected cached workbook values (177 outputs) were matched in explicit legacy
compatibility modes. Automated regression tests and synthetic examples cover
RF, geometry, link calculations, API validation and launcher behaviour.
These comparisons do not constitute independent engineering certification.

SatLink Lab is designed for learning, not operational planning or availability
prediction. The thermal-noise model excludes intermodulation and interference;
modem thresholds and additional link losses are manually entered. Orbital
visualisation is a simplified two-body model. See the model limitations.

## License and attribution

The original SatLink Lab software and its original associated documentation
are available under the [MIT License](LICENSE). Third-party components,
materials and branding remain subject to their respective rights and
permissions; see [notices](THIRD_PARTY_NOTICES.md).

This independent educational project does not claim endorsement by a
training institution, space agency or employer.
