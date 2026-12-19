from dataclasses import dataclass
from math import log10, pi
from .antenna import wavelength_m
from .constants import SI, Constants
from .units import positive, nonnegative, finite

@dataclass(frozen=True)
class PathLosses:
    atmosphere_db: float = 0
    rain_db: float = 0
    polarisation_db: float = 0
    pointing_db: float = 0

    def total_db(self) -> float:
        return sum(nonnegative(value, name) for name, value in vars(self).items())

def free_space_loss_db(distance_m: float, frequency_hz: float, constants: Constants = SI) -> float:
    return 20 * log10(4 * pi * positive(distance_m, "distance") / wavelength_m(frequency_hz, constants))

def isotropic_carrier_dbw(eirp: float, fspl: float, other_losses: float) -> float:
    # Isotropic-equivalent power, not actual received power at receiver flange.
    return finite(eirp, "EIRP") - finite(fspl, "FSPL") - nonnegative(other_losses, "other losses")
