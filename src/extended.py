"""Extended forward/return link modes using the shared SCPC RF engine."""
from dataclasses import dataclass
from typing import Literal

from .constants import Constants, SI
from .geometry import EarthStation, GeoSatellite
from .transmitter import Transmitter
from .receiver import Receiver
from .propagation import PathLosses
from .modem import Modem
from .scpc import SatelliteTransmitter, SatelliteCoverageEirp, ScpcScenario, ScpcResult, _calculate_link

@dataclass(frozen=True)
class LinkScenario:
    satellite: GeoSatellite
    transmitting_station: EarthStation
    receiving_station: EarthStation
    transmitter: Transmitter
    satellite_receiver: Receiver
    satellite_transmitter: SatelliteTransmitter | SatelliteCoverageEirp
    receiver: Receiver
    uplink_losses: PathLosses
    downlink_losses: PathLosses
    modem: Modem
    transponder_bandwidth_hz: float
    receiver_noise_bandwidth_hz: float | None
    required_ebn0_db: float
    direction: Literal["forward","return"] = "forward"
    carrier_mode: Literal["scpc","multi"] = "scpc"

def calculate_extended(s: LinkScenario, constants: Constants = SI) -> ScpcResult:
    """Explicit transmitter/receiver role, map or hardware EIRP, bandwidth sharing.

    Coverage G/T must correspond to the transmitting station; coverage EIRP
    must correspond to the receiving station. These are supplied values, not
    calculated geographic coverage contours.
    """
    if s.direction not in ("forward","return"):
        raise ValueError("direction must be forward or return")
    if s.carrier_mode not in ("scpc","multi"):
        raise ValueError("carrier mode must be scpc or multi")
    if s.carrier_mode == "scpc" and s.receiver_noise_bandwidth_hz is None:
        raise ValueError("SCPC requires explicit receiver noise bandwidth")
    internal = ScpcScenario(s.satellite, s.transmitting_station, s.receiving_station,
                            s.transmitter, s.satellite_receiver, s.satellite_transmitter, s.receiver,
                            s.uplink_losses, s.downlink_losses, s.modem, s.transponder_bandwidth_hz,
                            s.receiver_noise_bandwidth_hz if s.receiver_noise_bandwidth_hz is not None else s.transponder_bandwidth_hz,
                            s.required_ebn0_db)
    return _calculate_link(internal, constants, multi_carrier=s.carrier_mode=="multi",
                           direction=s.direction, occupied_noise_bandwidth=s.receiver_noise_bandwidth_hz is None)
