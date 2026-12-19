"""Run from repository root: python -m examples.scpc_demo"""
from src.geometry import EarthStation, GeoSatellite
from src.transmitter import Feeder, Transmitter
from src.receiver import Receiver, system_temperature_input_k
from src.propagation import PathLosses
from src.modem import Modem
from src.scpc import ScpcScenario, SatelliteTransmitter, calculate_scpc

def example_scenario() -> ScpcScenario:
    # Entirely synthetic, not an operator specification or an operational route.
    return ScpcScenario(
        satellite=GeoSatellite(100.0),
        gateway=EarthStation(4.0,102.0), terminal=EarthStation(6.0,116.0),
        gateway_tx=Transmitter(100,1,"saturated",14.2e9,2.4,.65,Feeder(direct_loss_db=1.5)),
        satellite_rx=Receiver(antenna_gain_dbi=35,system_temperature_k=system_temperature_input_k(260,.2,290,75)),
        satellite_tx=SatelliteTransmitter(80,1,"saturated",12.2e9,1.5,36),
        terminal_rx=Receiver(dish_diameter_m=1.8,aperture_efficiency=.65,system_temperature_k=150),
        uplink_losses=PathLosses(.3,.3,.2,.2),
        downlink_losses=PathLosses(.3,.2,.3,.2),
        modem=Modem(8e6,4,.75,.95,.98,.2,.05),
        transponder_bandwidth_hz=36e6,receiver_noise_bandwidth_hz=36e6,required_ebn0_db=6.5)

def main() -> None:
    r = calculate_scpc(example_scenario())
    print("SATELLITE LINK BUDGET ENGINEERING LAB — SCPC SYNTHETIC CASE")
    for label, value, unit in [
        ("Gateway EIRP",r.gateway_transmit.eirp_dbw,"dBW"),
        ("Uplink slant range",r.uplink_geometry.slant_range_km,"km"),
        ("Uplink FSPL",r.uplink_fspl_db,"dB"), ("Satellite G/T",r.satellite_gt_dbk,"dB/K"),
        ("Uplink C/N0",r.uplink_cn0_dbhz,"dB-Hz"), ("Satellite EIRP",r.satellite_eirp_dbw,"dBW"),
        ("Downlink slant range",r.downlink_geometry.slant_range_km,"km"),
        ("Downlink FSPL",r.downlink_fspl_db,"dB"), ("Terminal G/T",r.terminal_gt_dbk,"dB/K"),
        ("Downlink C/N0",r.downlink_cn0_dbhz,"dB-Hz"), ("Total C/N0",r.total_cn0_dbhz,"dB-Hz"),
        ("Total C/N",r.total_cn_db,"dB"), ("Occupied bandwidth",r.modem.occupied_bandwidth_hz/1e6,"MHz"),
        ("Allocated bandwidth",r.modem.allocated_bandwidth_hz/1e6,"MHz"),
        ("Available Eb/N0",r.available_ebn0_db,"dB"), ("Required Eb/N0",r.required_ebn0_db,"dB"),
        ("Link margin",r.link_margin_db,"dB")]:
        print(f"{label:25s} {value:10.2f} {unit}")
    print("Verdict:",r.verdict)
    print("Training-only thermal-noise model; no availability guarantee.")

if __name__ == "__main__":
    main()
