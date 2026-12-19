![SatLink Lab — Satellite Communications Engineering Laboratory](assets/branding/github-banner.png)

# SatLink Lab

**Satellite Communications Engineering Laboratory**  
*From Orbital Mechanics to End-to-End Link Performance*

**Version 1.0.0** · Offline Training · MIT License

Developed by **Muhammad Syahir Zulkurnain**.

SatLink Lab is an interactive, offline educational application for satellite communications engineering. It connects orbital geometry, RF fundamentals, modem parameters and end-to-end link performance through guided labs, transparent numerical substitutions and reusable calculators.

## Download SatLink Lab

[![Download for Windows](https://img.shields.io/badge/Download-Windows%20x64-007E80?style=for-the-badge&logo=windows)](https://github.com/syahirzulkurnain/satellite-link-budget/releases/download/v1.0.0/SatLinkLab-V1.0.0-Windows-x64.zip)

**Portable Windows Application — No installation required.**

1. Download the portable ZIP using the button above.
2. Extract the entire ZIP file.
3. Double-click `SatLinkLab.exe`.
4. The application opens automatically in your default browser.

No Python, Git or VS Code installation is required. Internet access is not required during normal operation.

> **Important:** Download the portable Windows x64 package, not the automatically generated **Source code (zip)**.

[View All Releases](https://github.com/syahirzulkurnain/satellite-link-budget/releases) | [User Guide (PDF)](docs/SatLink_Lab_User_Guide_V1.0.0.pdf)

## Features

| Module | Capabilities |
|---|---|
| Orbital Mechanics | Six Keplerian elements, staged orbital construction, ECI coordinates |
| Satellite Geometry | Look angles, slant range, elevation and visibility |
| Link Budget Labs | SCPC forward, SCPC coverage, Multi-Carrier forward, Multi-Carrier coverage and return link |
| Comparative Analysis | SCPC and Multi-Carrier performance comparison |
| Engineering Dashboards | Uplink, downlink and end-to-end link performance |
| Engineering Calculator | 29 interactive engineering calculators |
| Formula Reference | Engineering equations, units and model explanations |

## Supported Platforms

| Platform | Deployment Method |
|---|---|
| Windows x64 | Portable executable or Python source |
| Linux | Python source |
| macOS | Python source |

Windows source operation, Windows x64 portable packaging and Linux source tests have been exercised during development. Independent clean-PC and macOS acceptance have not been completed; compatibility is not guaranteed.

## Run from Source

For developers and users running Linux or macOS.

Install Git and a compatible Python 3 interpreter. Development testing used Python 3.14.3 on Windows.

Clone the repository:

```bash
git clone https://github.com/syahirzulkurnain/satellite-link-budget.git
cd satellite-link-budget
```

### Windows

```powershell
python launcher.py
```

### Linux and macOS

```bash
python3 launcher.py
```

The launcher starts a loopback-only server and opens the default browser.

No external runtime Python dependencies are required. If the default port is unavailable, the launcher prints an alternative local address.

Keep the console open during use. Press Ctrl+C to stop the application.

Do not open the HTML file directly.

The Windows executable is unsigned; follow your organisation's software execution policy.

## Engineering Validation

| Validation | Result |
|---|---|
| Automated Regression Tests | 125/125 PASS |
| Selected Workbook Reference Outputs | 177/177 PASS |
| Interactive Calculator Self-Test | 29/29 PASS |
| Windows x64 Portable Build | PASS |

Selected cached workbook values were matched in explicit legacy compatibility modes.

Automated regression tests and synthetic examples cover RF calculations, satellite geometry, orbital mechanics, link performance, API validation and launcher behaviour.

These comparisons do not constitute independent engineering certification.

## Documentation

- [User Guide](docs/User_Guide.md)
- [User Guide PDF](docs/SatLink_Lab_User_Guide_V1.0.0.pdf)
- [Technical Overview](docs/TECHNICAL_OVERVIEW.md)
- [Validation Summary](docs/VALIDATION_SUMMARY.md)
- [Known Limitations](docs/KNOWN_LIMITATIONS.md)
- [Changelog](CHANGELOG.md)

## Development

Run the automated test suite:

```bash
python -m unittest discover -s tests -v
```

Run the launcher self-test:

```bash
python launcher.py --self-test
```

Use `python3` where needed.

Windows developers can build a versioned portable application using:

```powershell
python -m pip install --only-binary=:all: -r packaging/requirements-build.txt
python packaging/build_windows.py
```

The generated release files are stored outside the source code repository.

## Engineering Scope and Limitations

SatLink Lab is designed for education, technical training and independent learning, not operational planning or availability prediction.

- Thermal-noise link budget model.
- Simplified two-body orbital mechanics.
- Manually supplied modem thresholds and additional propagation losses.
- No intermodulation or interference modelling.
- No operational availability prediction.

See [Known Limitations](docs/KNOWN_LIMITATIONS.md) for additional information.

## License and Attribution

The original SatLink Lab software and its original associated documentation are available under the [MIT License](LICENSE).

Third-party components, materials and branding remain subject to their respective rights and permissions. See [Third-Party Notices](THIRD_PARTY_NOTICES.md).

This independent educational project does not claim endorsement by any training institution, space agency or employer.

---

Developed by **Muhammad Syahir Zulkurnain**

*Continuous learning through practical engineering.*
