from dataclasses import dataclass
from .units import nonnegative, positive, db10, finite
from .constants import SI, Constants
from .antenna import dish_gain_dbi

def noise_temperature_k(noise_figure_db: float, reference_temperature_k: float = 290) -> float:
    return positive(reference_temperature_k, "reference temperature") * (10 ** (nonnegative(noise_figure_db, "noise figure")/10) - 1)

def system_temperature_input_k(antenna_temperature_k: float, feeder_loss_db: float,
                               feeder_physical_temperature_k: float, amplifier_noise_temperature_k: float) -> float:
    """Refer all contributions to antenna input, before passive feeder."""
    ta = nonnegative(antenna_temperature_k, "antenna temperature")
    loss = 10 ** (nonnegative(feeder_loss_db, "feeder loss")/10)
    tp = positive(feeder_physical_temperature_k, "feeder physical temperature")
    tl = nonnegative(amplifier_noise_temperature_k, "amplifier noise temperature")
    return positive(ta + (loss - 1)*tp + loss*tl, "system temperature")

def figure_of_merit_dbk(gain_dbi: float, system_temperature_k: float) -> float:
    return finite(gain_dbi, "receiver gain") - db10(system_temperature_k)

@dataclass(frozen=True)
class Receiver:
    """Specify G/T or calculate using antenna gain and coherent system temperature."""
    specified_gt_dbk: float | None = None
    antenna_gain_dbi: float | None = None
    dish_diameter_m: float | None = None
    aperture_efficiency: float | None = None
    system_temperature_k: float | None = None

    def gt_dbk(self, frequency_hz: float, constants: Constants = SI) -> float:
        inputs = (self.antenna_gain_dbi, self.dish_diameter_m, self.aperture_efficiency, self.system_temperature_k)
        if self.specified_gt_dbk is not None:
            if any(x is not None for x in inputs):
                raise ValueError("choose specified or calculated G/T, not both")
            return finite(self.specified_gt_dbk, "specified G/T")
        if self.system_temperature_k is None:
            raise ValueError("calculated G/T requires system noise temperature")
        if self.antenna_gain_dbi is not None:
            if self.dish_diameter_m is not None or self.aperture_efficiency is not None:
                raise ValueError("choose supplied antenna gain or dish inputs")
            gain = self.antenna_gain_dbi
        else:
            if self.dish_diameter_m is None or self.aperture_efficiency is None:
                raise ValueError("calculated antenna gain requires diameter and efficiency")
            gain = dish_gain_dbi(self.dish_diameter_m, self.aperture_efficiency, frequency_hz, constants)
        return figure_of_merit_dbk(gain, self.system_temperature_k)
