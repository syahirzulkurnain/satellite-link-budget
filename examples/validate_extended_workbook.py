"""Validate private workbook sheets 05–08 without copying the workbook."""
from argparse import ArgumentParser
from pathlib import Path
from dataclasses import replace
from src.constants import Constants
from src.geometry import GeoSatellite, EarthStation
from src.transmitter import Transmitter, Feeder
from src.receiver import Receiver
from src.propagation import PathLosses
from src.modem import Modem
from src.scpc import SatelliteCoverageEirp, SatelliteTransmitter
from src.extended import LinkScenario, calculate_extended
from examples.validate_scpc_workbook import read_numeric_cells

SHEETS = ("05 Calc · SCPC Coverage", "06 Calc · Multi-Carrier", "07 Calc · MC Coverage", "08 Calc · MC Return Link")

def build(c,sheet):
    mode=sheet[:2];mc=mode!="05";ret=mode=="08"
    def v(ref):
        if ref not in c: raise ValueError(f"Missing cached numeric value: {sheet} {ref}")
        return c[ref]
    def n(row): return v("C"+str(row))
    tx_site="E" if ret else "B";rx_site="B" if ret else "E"
    feeder=Feeder(direct_loss_db=n(39)) if ret else Feeder(length_m=n(34),loss_db_per_m=n(35),filter_loss_db=n(36),connector_count=int(n(37)),connector_loss_db=n(38))
    tx=Transmitter(n(31),0 if ret else n(32),"operating" if ret else "saturated",n(40)*1e9,n(43),n(44),feeder)
    if mode=="06":
        L=10**(n(64)/10)
        legacy_t=n(63)/L+n(65)*(1-1/L)+n(66)
        sat_rx=Receiver(antenna_gain_dbi=n(68),system_temperature_k=legacy_t)
        sat_tx=SatelliteTransmitter(n(81),n(82),"saturated",n(85)*1e9,n(84),n(88))
    else:
        sat_rx=Receiver(specified_gt_dbk=n(69))
        sat_tx=SatelliteCoverageEirp(n(89),n(85)*1e9,"operating" if mode=="05" else "saturated",0 if mode=="05" else n(82))
    r=110 if mc else 106;m=127 if mc else 123;loss=101 if mc else 97
    rx=Receiver(dish_diameter_m=n(r),aperture_efficiency=n(r+1),system_temperature_k=sum(n(i) for i in range(r+3,r+6)))
    modem=Modem(n(m)*1e6,int(n(m+1)),n(m+3),n(m+4),n(m+5),n(m+6),.05)
    scenario=LinkScenario(GeoSatellite(v("B7"),v("B8")),EarthStation(v(tx_site+"13"),v(tx_site+"14")),
                          EarthStation(v(rx_site+"13"),v(rx_site+"14")),tx,sat_rx,sat_tx,rx,
                          PathLosses(*(n(i) for i in range(54,58))),PathLosses(*(n(i) for i in range(loss,loss+4))),
                          modem,(n(90) if mc else n(72))*1e6,None if mc else n(72)*1e6,n(m+17),
                          "return" if ret else "forward","multi" if mc else "scpc")
    return scenario,Constants(n(41),n(70),v("B9"),n(65))

def checks(r,mode):
    mc=mode!="05";d=97 if mc else 93;t=110 if mc else 106;m=127 if mc else 123
    vals=[(33,r.transmitting_station.operating_power_dbw),(39,r.transmitting_station.feeder_loss_db),
          (45,r.transmitting_station.antenna_gain_dbi),(46,r.transmitting_station.eirp_dbw),
          (50,r.uplink_geometry.longitude_difference_deg),(51,r.uplink_geometry.central_angle_deg),
          (52,r.uplink_geometry.slant_range_km),(53,r.uplink_fspl_db),(58,r.uplink_other_losses_db),
          (59,r.uplink_isotropic_carrier_dbw),(69,r.satellite_gt_dbk),(74,r.uplink_cn0_dbhz),(75,r.uplink_cn_db),
          (d,r.downlink_geometry.longitude_difference_deg),(d+1,r.downlink_geometry.central_angle_deg),
          (d+2,r.downlink_geometry.slant_range_km),(d+3,r.downlink_fspl_db),(d+8,r.downlink_other_losses_db),
          (d+9,r.downlink_isotropic_carrier_dbw),
          (t+7,r.receiving_station_gt_dbk),(t+8,r.downlink_cn0_dbhz),(t+9,r.downlink_cn_db),
          (t+13,r.total_cn_db),(t+14,r.total_cn0_dbhz),
          (m+2,r.modem.bits_per_symbol),(m+7,r.modem.gross_rate_bps/1e6),(m+8,r.modem.symbol_rate_baud/1e6),
          (m+9,r.modem.occupied_bandwidth_hz/1e6),(m+10,r.modem.allocated_bandwidth_hz/1e6),
          (m+14,r.available_ebn0_db),(m+18,r.link_margin_db)]
    vals=[(i,x) for i,x in vals if x is not None]
    # C89 is an input (not an independently calculated output) in coverage modes.
    if mode=="06": vals.append((89,r.full_transponder_eirp_dbw))
    if mc: vals += [(91,r.modem.occupied_bandwidth_hz/1e6),(92,r.power_share_adjustment_db),(93,r.satellite_eirp_dbw)]
    return [(f"C{i}",x) for i,x in vals]

def validate(path):
    total=passed=0
    print("P06 — EXTENDED LINK WORKBOOK COMPATIBILITY VALIDATION")
    for sheet in SHEETS:
        c=read_numeric_cells(path,sheet)
        s,constants=build(c,sheet)
        r=calculate_extended(s,constants)
        vals=checks(r,sheet[:2]);bad=[]
        for ref,num in vals:
            if ref not in c: raise ValueError(f"Missing cached result {sheet} {ref}")
            if abs(num-c[ref])>0.01: bad.append((ref,c[ref],num))
        n=len(vals);total+=n;passed+=n-len(bad)
        print(f"{sheet}: {n-len(bad)}/{n} PASS | C/N0 {r.total_cn0_dbhz:.2f} dB-Hz | Link margin {r.link_margin_db:+.2f} dB")
        for ref,excel,python in bad: print(f"  FAIL {ref}: Excel {excel:.6f}, Python {python:.6f}")
    print(f"RESULT: {passed}/{total} PASS. Original workbook unchanged.")
    return 0 if passed==total else 1

def main():
    p=ArgumentParser(description=__doc__);p.add_argument("workbook",nargs="?");a=p.parse_args()
    raw=a.workbook or input("Paste the full path to your Excel workbook (then Enter): ")
    path=Path(raw.strip().strip('"').strip("'"))
    try: return validate(path)
    except (OSError,ValueError,KeyError) as e: print("VALIDATION STOPPED:",e);return 2

if __name__=="__main__": raise SystemExit(main())
