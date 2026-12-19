from math import log10
from .units import finite, db10
from .constants import SI, Constants

def carrier_to_noise_density_dbhz(isotropic_carrier_dbw: float, gt_dbk: float, constants: Constants = SI) -> float:
    return finite(isotropic_carrier_dbw, "isotropic carrier") + finite(gt_dbk, "G/T") - db10(constants.boltzmann_j_k)

def combine_cn0_dbhz(*legs_dbhz: float) -> float:
    """Reciprocal addition in linear units, evaluated stably in dB."""
    if not legs_dbhz:
        raise ValueError("at least one leg is required")
    legs = [finite(x, "C/N0") for x in legs_dbhz]
    low = min(legs)
    return low - 10 * log10(sum(10 ** ((low-x)/10) for x in legs))

def carrier_to_noise_db(cn0_dbhz: float, noise_bandwidth_hz: float) -> float:
    return finite(cn0_dbhz, "C/N0") - db10(noise_bandwidth_hz)

def ebn0_db(cn0_dbhz: float, net_rate_bps: float) -> float:
    return finite(cn0_dbhz, "C/N0") - db10(net_rate_bps)
