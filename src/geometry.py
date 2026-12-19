from dataclasses import dataclass
from math import acos, atan2, cos, degrees, hypot, radians, sin
from .constants import SI, Constants
from .units import finite, positive

@dataclass(frozen=True)
class EarthStation:
    latitude_deg: float
    longitude_deg: float

@dataclass(frozen=True)
class GeoSatellite:
    longitude_deg: float
    altitude_km: float = 35_786.0

@dataclass(frozen=True)
class GeometryResult:
    longitude_difference_deg: float
    central_angle_deg: float
    slant_range_km: float
    elevation_deg: float
    azimuth_deg: float | None
    visible: bool

def geo_geometry(station: EarthStation, satellite: GeoSatellite, constants: Constants = SI) -> GeometryResult:
    """Spherical Earth, equatorial geostationary satellite. Azimuth clockwise from north."""
    lat = finite(station.latitude_deg, "latitude")
    if not -90 <= lat <= 90:
        raise ValueError("latitude must be between -90 and 90 degrees")
    lon = finite(station.longitude_deg, "longitude")
    slon = finite(satellite.longitude_deg, "satellite longitude")
    if abs(lon) > 180 or abs(slon) > 180:
        raise ValueError("longitude must be in [-180, 180]")
    altitude = positive(satellite.altitude_km, "altitude")
    re = positive(constants.earth_radius_km, "Earth radius")
    rs = re + altitude
    delta = (slon - lon + 180) % 360 - 180
    dl, phi = radians(delta), radians(lat)
    co = max(-1, min(1, cos(phi) * cos(dl)))
    gamma = acos(co)
    # Stable local east/north/up vector, avoids cancellation at sub-satellite point.
    east = rs * sin(dl)
    north = -rs * sin(phi) * cos(dl)
    up = rs * co - re
    horizontal = hypot(east, north)
    elevation = degrees(atan2(up, horizontal))
    azimuth = None if horizontal < 1e-9 or abs(lat) == 90 else degrees(atan2(east, north)) % 360
    return GeometryResult(abs(delta), degrees(gamma), hypot(horizontal, up), elevation, azimuth, elevation > 0)
