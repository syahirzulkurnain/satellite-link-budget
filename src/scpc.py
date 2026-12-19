"""SCPC full-transponder, hardware-based forward-link training model."""
from dataclasses import dataclass
from .constants import SI, Constants
from .geometry import GeoSatellite, EarthStation, GeometryResult, geo_geometry
from .transmitter import Transmitter, TransmitResult, transmit_chain, operating_power_dbw, eirp_dbw
from .propagation import PathLosses, free_space_loss_db, isotropic_carrier_dbw
from .receiver import Receiver
from .modem import Modem, ModemResult, modem_rates
from .link import carrier_to_noise_density_dbhz, combine_cn0_dbhz, carrier_to_noise_db, ebn0_db
from .units import positive, finite

@dataclass(frozen=True)
class SatelliteTransmitter:
    power_w: float
    backoff_db: float
    power_basis: str
    frequency_hz: float
    feeder_loss_db: float
    antenna_gain_dbi: float

@dataclass(frozen=True)
class ScpcScenario:
    satellite: GeoSatellite
    gateway: EarthStation
    terminal: EarthStation
    gateway_tx: Transmitter
    satellite_rx: Receiver
    satellite_tx: SatelliteTransmitter
    terminal_rx: Receiver
    uplink_losses: PathLosses
    downlink_losses: PathLosses
    modem: Modem
    transponder_bandwidth_hz: float
    receiver_noise_bandwidth_hz: float
    required_ebn0_db: float

@dataclass(frozen=True)
class ScpcResult:
    uplink_geometry: GeometryResult
    downlink_geometry: GeometryResult
    gateway_transmit: TransmitResult
    satellite_gt_dbk: float
    satellite_eirp_dbw: float
    terminal_gt_dbk: float
    uplink_fspl_db: float
    downlink_fspl_db: float
    uplink_other_losses_db: float
    downlink_other_losses_db: float
    uplink_isotropic_carrier_dbw: float
    downlink_isotropic_carrier_dbw: float
    uplink_cn0_dbhz: float
    downlink_cn0_dbhz: float
    total_cn0_dbhz: float
    uplink_cn_db: float
    downlink_cn_db: float
    total_cn_db: float
    modem: ModemResult
    transponder_bandwidth_hz: float
    receiver_noise_bandwidth_hz: float
    available_ebn0_db: float
    required_ebn0_db: float
    link_margin_db: float
    geometry_visible: bool
    bandwidth_fits: bool
    verdict: str

def calculate_scpc(s: ScpcScenario, constants: Constants = SI) -> ScpcResult:
    """Thermal-noise-only, fixed satellite operating point; no availability prediction."""
    tp = positive(s.transponder_bandwidth_hz, "transponder bandwidth")
    bn = positive(s.receiver_noise_bandwidth_hz, "receiver noise bandwidth")
    req = finite(s.required_ebn0_db, "required Eb/N0")
    up = geo_geometry(s.gateway, s.satellite, constants)
    dn = geo_geometry(s.terminal, s.satellite, constants)
    tx = transmit_chain(s.gateway_tx, constants)
    uplink_hz = positive(s.gateway_tx.frequency_hz, "uplink frequency")
    downlink_hz = positive(s.satellite_tx.frequency_hz, "downlink frequency")
    uf = free_space_loss_db(up.slant_range_km*1000, uplink_hz, constants)
    df = free_space_loss_db(dn.slant_range_km*1000, downlink_hz, constants)
    ul = s.uplink_losses.total_db()
    dl = s.downlink_losses.total_db()
    cu = isotropic_carrier_dbw(tx.eirp_dbw, uf, ul)
    sat_gt = s.satellite_rx.gt_dbk(uplink_hz, constants)
    sat_power = operating_power_dbw(s.satellite_tx.power_w, s.satellite_tx.backoff_db, s.satellite_tx.power_basis)
    sat_eirp = eirp_dbw(sat_power, s.satellite_tx.feeder_loss_db, s.satellite_tx.antenna_gain_dbi)
    cd = isotropic_carrier_dbw(sat_eirp, df, dl)
    terminal_gt = s.terminal_rx.gt_dbk(downlink_hz, constants)
    u = carrier_to_noise_density_dbhz(cu, sat_gt, constants)
    d = carrier_to_noise_density_dbhz(cd, terminal_gt, constants)
    total = combine_cn0_dbhz(u, d)
    rates = modem_rates(s.modem)
    available = ebn0_db(total, s.modem.net_rate_bps)
    margin = available - req
    visible = up.visible and dn.visible
    fits = rates.allocated_bandwidth_hz <= tp
    verdict = ("NOT_VISIBLE" if not visible else "BANDWIDTH_EXCEEDS_TRANSPONDER" if not fits else
               "AT_THRESHOLD" if abs(margin) <= 1e-9 else "POSITIVE_THERMAL_MARGIN" if margin > 0 else "NEGATIVE_THERMAL_MARGIN")
    return ScpcResult(up, dn, tx, sat_gt, sat_eirp, terminal_gt, uf, df, ul, dl, cu, cd,
                      u, d, total, carrier_to_noise_db(u,bn), carrier_to_noise_db(d,bn), carrier_to_noise_db(total,bn),
                      rates, tp, bn, available, req, margin, visible, fits, verdict)
