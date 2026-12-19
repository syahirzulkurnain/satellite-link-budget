from math import pi
from .constants import SI, Constants
from .units import positive, fraction, db10

def wavelength_m(frequency_hz: float, constants: Constants = SI) -> float:
    return positive(constants.speed_of_light_m_s, "speed of light") / positive(frequency_hz, "frequency")

def dish_gain_dbi(diameter_m: float, efficiency: float, frequency_hz: float, constants: Constants = SI) -> float:
    diameter = positive(diameter_m, "diameter")
    eta = fraction(efficiency, "aperture efficiency")
    return db10(eta * (pi * diameter / wavelength_m(frequency_hz, constants)) ** 2)
