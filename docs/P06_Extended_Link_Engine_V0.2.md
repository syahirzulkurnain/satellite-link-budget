# P06 Extended link engine V0.2

P06.1–P06.4: SCPC coverage, multi-carrier hardware forward, multi-carrier coverage forward, and multi-carrier coverage return. Existing SCPC API remains compatible. This update replaces only src/scpc.py and adds extended.py, examples, tests and documentation. The shared engine avoids duplicating RF formulas.

Run from the project root:

    python -m unittest discover -s tests -v
    python -m examples.extended_demo
    python -m examples.validate_extended_workbook

The final command prompts for the private workbook path. Keep the workbook outside GitHub. It compares selected numeric cached outputs, using the training workbook's approximations and legacy receiver conventions, without changing the file.

Expected for the reviewed workbook: 31 + 35 + 34 + 34 = 134/134 PASS. Existing SCPC workbook validation still produces 32/32 PASS.

Coverage EIRP basis is explicit: operating means do not subtract backoff; saturated means subtract it once. Worksheet 05's supplied EIRP is treated as operating, while worksheets 07 and 08 treat the supplied reference EIRP as saturated to reproduce their formulas. These are workbook compatibility assumptions and should not be generalized to all operator coverage maps. Sheet 08 terminal power is operating power with direct feeder loss; transmitting and receiving sites are explicit roles. For multi-carrier, the equal-power-spectral-density training model uses occupied carrier bandwidth divided by transponder bandwidth; guard allocation is checked independently. This does not solve real transponder load optimization or interference. A carrier occupying more than its transponder is rejected. Positive thermal margin alone is not a guarantee of availability.

The existing ScpcResult retains legacy gateway_transmit/terminal_gt_dbk names; extended mode consumers should use transmitting_station and receiving_station_gt_dbk aliases and the direction field. satellite_eirp_dbw is per-carrier; full_transponder_eirp_dbw is the operating full-transponder value.

The package does not contain or embed private workbook values. The demo uses synthetic examples. This is a training core, not an operational link guarantee.
