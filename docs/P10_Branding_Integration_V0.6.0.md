# P10 — SatLink Lab branding integration
Build: V0.6.0 | 20 December 2026 | Project 01

## Identity
- SatLink Lab — Satellite Communications Engineering Laboratory
- Tagline: From Orbital Mechanics to End-to-End Link Performance
- Developer: Muhammad Syahir Zulkurnain
- Colours: #13263E (navy), #007E80 (teal), #FFC265 (amber)
- GitHub repository: syahirzulkurnain/satellite-link-budget (unchanged)

The project uses the developer-supplied and committed branding baseline.
No image redesign, new packages, internet dependencies or calculation changes.
The current UI displays V0.6.0, not the future V1.0 release number.

## Integration
- Browser title and favicon now display the SatLink Lab identity.
- Header uses the approved master symbol, wordmark and full product name.
- About displays approved banner, author, version, repository, training scope,
  and model limitations. Navigation and scenario state remain unchanged.
- Local server exposes only /favicon.ico, /brand/mark.png and /brand/banner.png
  from the exact allowlist in app.py. Arbitrary asset paths remain inaccessible.
- Existing Windows application icon and V1.0 splash artwork are retained for P12.
  The splash supplied is labelled V1.0 and is not shown on V0.6.0.

## GitHub repository presentation (manual steps)
The existing repository README is not replaced in this patch, because its
current contents may include developer edits. Add this line at the very top
of the repository README, above its existing heading:

```markdown
![SatLink Lab — Satellite Communications Engineering Laboratory](assets/branding/github-banner.png)
```

Update the project name in the README heading if desired, while retaining
existing setup and test instructions. Do not edit the profile repository.
Set the repository social preview using the existing
assets/branding/social-preview.png in repository settings if available.
This is a separate GitHub action; the local patch does not publish anything
or change repository visibility. Keep private course/workbook inputs out of
any public release.

## Acceptance
- 111 Python tests passed (106 existing + 5 branding tests).
- Asset route MIME types and bytes, health/version, and blocked non-allowlisted
  paths/origins tested.
- JavaScript syntax and simulated DOM navigation passed; actual Windows browser
  visual acceptance still required.
- On Windows: confirm tab icon/title, header, About/banner and version. Open
  calculator and one existing link lab and check their expected results.
- P09 low-severity validation/notation backlog is retained; no changes to
  mathematical formulas or engine were made in this milestone.

Stop app.py with Ctrl+C, extract patch into repo root and replace changed
files. Existing assets/branding must remain in the repository. Run:
```powershell
python -m unittest discover -s tests -v
python app.py
```
Open http://127.0.0.1:8000. Refresh the tab if its favicon or title is stale.
