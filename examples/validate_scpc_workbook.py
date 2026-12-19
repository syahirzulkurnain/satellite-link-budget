"""Private local SCPC workbook compatibility check. No third-party dependencies.

Usage: python -m examples.validate_scpc_workbook [path_to_workbook.xlsx]
Reads cached Excel cell values without copying, modifying, or uploading the workbook.
"""
from argparse import ArgumentParser
from dataclasses import replace
from math import isfinite
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET
from zipfile import ZipFile, BadZipFile
import posixpath
import sys

from src.constants import Constants, SI
from src.geometry import GeoSatellite, EarthStation
from src.transmitter import Feeder, Transmitter
from src.receiver import Receiver, system_temperature_input_k
from src.propagation import PathLosses
from src.modem import Modem
from src.scpc import ScpcScenario, SatelliteTransmitter, calculate_scpc

SS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
SHEET = "04 Calc · SCPC"

def read_numeric_cells(path: Path, sheet_name: str = SHEET) -> dict[str, float]:
    """Read only numeric cells (including cached formula results) in one XLSX sheet."""
    with ZipFile(path) as archive:
        book = ET.fromstring(archive.read("xl/workbook.xml"))
        refs = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        matches = [s for s in book.findall(f".//{{{SS}}}sheet") if s.get("name") == sheet_name]
        if len(matches) != 1:
            raise ValueError(f"Expected worksheet '{sheet_name}' was not found")
        rid = matches[0].get(f"{{{REL}}}id")
        rel = next((r for r in refs.findall(f"{{{PKG}}}Relationship") if r.get("Id") == rid), None)
        if rel is None or rel.get("TargetMode") == "External":
            raise ValueError("Worksheet relationship not found or external")
        target = rel.get("Target", "")
        part = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("xl", target))
        if not part.startswith("xl/") or ".." in PurePosixPath(part).parts:
            raise ValueError("Unexpected worksheet location")
        root = ET.fromstring(archive.read(part))
        output = {}
        for cell in root.findall(f".//{{{SS}}}c"):
            ref = cell.get("r")
            v = cell.find(f"{{{SS}}}v")
            if ref and cell.get("t", "n") == "n" and v is not None and v.text:
                try:
                    num = float(v.text)
                except ValueError:
                    continue
                if isfinite(num):
                    output[ref] = num
        return output

def scenario_from_cells(cells):
    def v(ref):
        if ref not in cells:
            raise ValueError(f"Missing numeric/cached value in cell {ref}; open workbook in Excel, recalculate and save")
        return cells[ref]
    # Legacy mode exactly reproduces workbook's satellite G/T convention:
    # temperature after feeder with unadjusted gain. This is intentionally
    # NOT the validated reference-plane convention used by the engineering mode.
    t_a, loss, t_phys, t_lna = (v(x) for x in ("C64","C65","C66","C67"))
    L = 10 ** (loss/10)
    legacy_t = t_a/L + t_phys*(1-1/L) + t_lna
    coherent_t = system_temperature_input_k(t_a,loss,t_phys,t_lna)
    constants = Constants(v("C42"), v("C71"), v("B9"), v("C66"))
    if v("C42") != v("C87"):
        raise ValueError("Different uplink/downlink speed-of-light constants are not supported")
    scenario = ScpcScenario(
        satellite=GeoSatellite(v("B7"),v("B8")), gateway=EarthStation(v("B13"),v("B14")),
        terminal=EarthStation(v("E13"),v("E14")),
        gateway_tx=Transmitter(v("C32"),v("C33"),"saturated",v("C41")*1e9,v("C44"),v("C45"),
                               Feeder(length_m=v("C35"),loss_db_per_m=v("C36"),filter_loss_db=v("C37"),
                                      connector_count=int(v("C38")),connector_loss_db=v("C39"))),
        satellite_rx=Receiver(antenna_gain_dbi=v("C69"),system_temperature_k=legacy_t),
        satellite_tx=SatelliteTransmitter(v("C82"),v("C83"),"saturated",v("C86")*1e9,v("C85"),v("C89")),
        terminal_rx=Receiver(dish_diameter_m=v("C107"),aperture_efficiency=v("C108"),
                             system_temperature_k=v("C110")+v("C111")+v("C112")),
        uplink_losses=PathLosses(v("C55"),v("C56"),v("C57"),v("C58")),
        downlink_losses=PathLosses(v("C98"),v("C99"),v("C100"),v("C101")),
        modem=Modem(v("C124")*1e6,int(v("C125")),v("C127"),v("C128"),v("C129"),v("C130"),.05),
        transponder_bandwidth_hz=v("C73")*1e6, receiver_noise_bandwidth_hz=v("C73")*1e6,
        required_ebn0_db=v("C141"))
    corrected = replace(scenario, satellite_rx=Receiver(antenna_gain_dbi=v("C69"),system_temperature_k=coherent_t))
    return scenario, corrected, constants

def checks_for(result):
    r=result
    return [
        ("C34","Gateway operating power",r.gateway_transmit.operating_power_dbw),
        ("C40","Gateway feeder loss",r.gateway_transmit.feeder_loss_db),
        ("C46","Gateway antenna gain",r.gateway_transmit.antenna_gain_dbi),
        ("C47","Gateway EIRP",r.gateway_transmit.eirp_dbw),
        ("C51","Uplink longitude difference",r.uplink_geometry.longitude_difference_deg),
        ("C52","Uplink central angle",r.uplink_geometry.central_angle_deg),
        ("C53","Uplink slant range (km)",r.uplink_geometry.slant_range_km),
        ("C54","Uplink FSPL",r.uplink_fspl_db),
        ("C59","Uplink other losses",r.uplink_other_losses_db),
        ("C60","Uplink isotropic carrier",r.uplink_isotropic_carrier_dbw),
        ("C70","Satellite G/T",r.satellite_gt_dbk),
        ("C75","Uplink C/N0",r.uplink_cn0_dbhz),
        ("C76","Uplink C/N",r.uplink_cn_db),
        ("C90","Satellite EIRP",r.satellite_eirp_dbw),
        ("C94","Downlink longitude difference",r.downlink_geometry.longitude_difference_deg),
        ("C95","Downlink central angle",r.downlink_geometry.central_angle_deg),
        ("C96","Downlink slant range (km)",r.downlink_geometry.slant_range_km),
        ("C97","Downlink FSPL",r.downlink_fspl_db),
        ("C102","Downlink other losses",r.downlink_other_losses_db),
        ("C103","Downlink isotropic carrier",r.downlink_isotropic_carrier_dbw),
        ("C114","Terminal G/T",r.terminal_gt_dbk),
        ("C115","Downlink C/N0",r.downlink_cn0_dbhz),
        ("C116","Downlink C/N",r.downlink_cn_db),
        ("C120","Total C/N",r.total_cn_db),
        ("C121","Total C/N0",r.total_cn0_dbhz),
        ("C126","Bits per symbol",r.modem.bits_per_symbol),
        ("C131","Transmission rate (Mbps)",r.modem.gross_rate_bps/1e6),
        ("C132","Symbol rate (MBaud)",r.modem.symbol_rate_baud/1e6),
        ("C133","Occupied bandwidth (MHz)",r.modem.occupied_bandwidth_hz/1e6),
        ("C134","Allocated bandwidth (MHz)",r.modem.allocated_bandwidth_hz/1e6),
        ("C138","Available Eb/N0",r.available_ebn0_db),
        ("C142","Link margin",r.link_margin_db)
    ]

def validate(path: Path) -> int:
    cells=read_numeric_cells(path)
    legacy, corrected, constants=scenario_from_cells(cells)
    r=calculate_scpc(legacy,constants)
    checks=checks_for(r)
    failures=0
    print("P05.2 — SCPC WORKBOOK COMPATIBILITY VALIDATION")
    print("Reference: cached worksheet results (legacy constants and G/T convention)")
    print(f'{"Cell":<6} {"Parameter":<32} {"Excel":>12} {"Python":>12} {"Delta":>12}  Result')
    for ref,label,result in checks:
        if ref not in cells:
            raise ValueError(f"No cached value for {ref}; open, recalculate and save workbook")
        target=cells[ref]
        delta=result-target
        match=abs(delta)<=0.01
        failures += not match
        print(f"{ref:<6} {label:<32} {target:12.4f} {result:12.4f} {delta:12.6f}  {'PASS' if match else 'FAIL'}")
    print(f"RESULT: {len(checks)-failures}/{len(checks)} PASS (absolute tolerance 0.01 in each displayed unit)")
    print()
    # Separate diagnostic, not a legacy equality test. Keep original Earth radius
    # and geometry while applying exact c/k and antenna-input reference plane.
    coherent=calculate_scpc(corrected,replace(SI,earth_radius_km=constants.earth_radius_km,
                                                reference_temperature_k=constants.reference_temperature_k))
    print("ENGINEERING DIAGNOSTIC — exact c/k and coherent satellite G/T reference plane")
    for label,a,b in [
       ("Satellite G/T",r.satellite_gt_dbk,coherent.satellite_gt_dbk),
       ("Total C/N0",r.total_cn0_dbhz,coherent.total_cn0_dbhz),
       ("Link margin",r.link_margin_db,coherent.link_margin_db)]:
        print(f"{label:18s}: legacy {a:.4f} -> diagnostic {b:.4f} (delta {b-a:+.4f})")
    print("Diagnostic is not full engineering certification. The original workbook was not changed.")
    return 1 if failures else 0

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("workbook",nargs="?",help="Path to the private original XLSX")
    args=parser.parse_args()
    raw=args.workbook or input("Paste the full path to your Excel workbook (then Enter): ")
    path=Path(raw.strip().strip('"').strip("'")).expanduser()
    try:
        if path.suffix.lower() != ".xlsx" or not path.is_file():
            raise ValueError("Choose an existing .xlsx file")
        return validate(path)
    except (ValueError, OSError, BadZipFile, ET.ParseError, KeyError) as exc:
        print(f"VALIDATION STOPPED: {exc}",file=sys.stderr)
        return 2

if __name__=="__main__":
    sys.exit(main())
