from dataclasses import dataclass

@dataclass(frozen=True)
class Constants:
    speed_of_light_m_s: float = 299_792_458.0
    boltzmann_j_k: float = 1.380_649e-23
    earth_radius_km: float = 6378.0
    reference_temperature_k: float = 290.0

SI = Constants()
# Explicit legacy option for reproducing training-workbook approximations.
WORKBOOK = Constants(speed_of_light_m_s=300_000_000.0, boltzmann_j_k=1.38e-23)
