"""Synthetic scenario demonstrations: python -m examples.extended_demo"""
from dataclasses import replace
from .scpc_demo import example_scenario
from src.scpc import SatelliteCoverageEirp
from src.extended import LinkScenario, calculate_extended
from src.receiver import Receiver
from src.transmitter import Transmitter

def synthetic_cases() -> dict[str, LinkScenario]:
    base=example_scenario()
    common=LinkScenario(base.satellite,base.gateway,base.terminal,base.gateway_tx,base.satellite_rx,
                        base.satellite_tx,base.terminal_rx,base.uplink_losses,base.downlink_losses,
                        base.modem,base.transponder_bandwidth_hz,base.receiver_noise_bandwidth_hz,base.required_ebn0_db)
    coverage=replace(common,satellite_receiver=Receiver(specified_gt_dbk=10),
                     satellite_transmitter=SatelliteCoverageEirp(52,12.2e9,"operating"))
    mc=replace(common,carrier_mode="multi",receiver_noise_bandwidth_hz=None,
               satellite_transmitter=replace(base.satellite_tx,backoff_db=4))
    mc_coverage=replace(coverage,carrier_mode="multi",receiver_noise_bandwidth_hz=None,
                        satellite_transmitter=SatelliteCoverageEirp(55,12.2e9,"saturated",4))
    ret=replace(mc_coverage,direction="return",transmitting_station=base.terminal,receiving_station=base.gateway,
                transmitter=Transmitter(20,0,"operating",14.2e9,1.8,.65,base.gateway_tx.feeder),
                satellite_receiver=Receiver(specified_gt_dbk=9),
                satellite_transmitter=SatelliteCoverageEirp(56,12.2e9,"saturated",4),
                receiver=Receiver(dish_diameter_m=2.4,aperture_efficiency=.65,system_temperature_k=150))
    return {"SCPC Coverage":coverage,"Multi-Carrier":mc,"MC Coverage":mc_coverage,"MC Return":ret}

def main():
    print("EXTENDED LINK ENGINE — SYNTHETIC TRAINING CASES")
    print(f"{'Mode':<18} {'Full EIRP':>10} {'Share dB':>10} {'Carrier':>10} {'C/N0 total':>12} {'Margin':>10}")
    for name,s in synthetic_cases().items():
        r=calculate_extended(s)
        print(f"{name:<18} {r.full_transponder_eirp_dbw:10.2f} {r.power_share_adjustment_db:10.2f} {r.satellite_eirp_dbw:10.2f} {r.total_cn0_dbhz:12.2f} {r.link_margin_db:10.2f}")
    print("EIRP in dBW; C/N0 in dB-Hz; share and margin in dB. No availability guarantee.")

if __name__ == "__main__":
    main()
