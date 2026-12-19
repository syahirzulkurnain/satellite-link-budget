"""Classical elliptic two-body orbit lab, Earth-centred inertial coordinates.

No epoch, perturbation model, Earth rotation or live satellite propagation.
"""
from dataclasses import dataclass
from math import asin, atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from .units import finite, positive

EARTH_MU_KM3_S2 = 398600.4418
EARTH_RADIUS_KM = 6378.0

@dataclass(frozen=True)
class OrbitalElements:
    raan_deg: float
    inclination_deg: float
    argument_of_perigee_deg: float
    eccentricity: float
    true_anomaly_deg: float
    semi_major_axis_km: float

@dataclass(frozen=True)
class OrbitalResult:
    radius_km: float
    perigee_radius_km: float
    apogee_radius_km: float
    altitude_km: float
    period_minutes: float
    velocity_km_s: float
    eci_x_km: float
    eci_y_km: float
    eci_z_km: float
    geocentric_latitude_deg: float
    inertial_longitude_deg: float | None
    notes: tuple[str,...]

@dataclass(frozen=True)
class OrbitStage:
    name: str
    description: str
    elements: OrbitalElements
    points_eci_km: tuple[tuple[float,float,float], ...]
    satellite_eci_km: tuple[float,float,float]

def _validate(el: OrbitalElements, earth_radius_km: float) -> None:
    for angle,label in [(el.raan_deg,"RAAN"),(el.argument_of_perigee_deg,"argument of perigee"),(el.true_anomaly_deg,"true anomaly")]:
        if not 0<=finite(angle,label)<360:
            raise ValueError(f"{label} must be in [0, 360) degrees")
    if not 0<=finite(el.inclination_deg,"inclination")<=180:
        raise ValueError("inclination must be in [0, 180] degrees")
    e=finite(el.eccentricity,"eccentricity")
    if not 0<=e<1:
        raise ValueError("only bound elliptical or circular orbits (0 <= e < 1) are supported")
    a=positive(el.semi_major_axis_km,"semi-major axis")
    if a*(1-e)<=positive(earth_radius_km,"Earth radius"):
        raise ValueError("perigee intersects or touches the model Earth")

def _position(el: OrbitalElements, nu_rad: float):
    e,a=el.eccentricity,el.semi_major_axis_km
    O,inc,w=map(radians,(el.raan_deg,el.inclination_deg,el.argument_of_perigee_deg))
    r=a*(1-e*e)/(1+e*cos(nu_rad));u=w+nu_rad
    x=r*(cos(O)*cos(u)-sin(O)*sin(u)*cos(inc))
    y=r*(sin(O)*cos(u)+cos(O)*sin(u)*cos(inc))
    z=r*sin(u)*sin(inc)
    return r,x,y,z

def calculate_orbit(el: OrbitalElements, earth_radius_km: float=EARTH_RADIUS_KM,
                    mu_km3_s2: float=EARTH_MU_KM3_S2) -> OrbitalResult:
    _validate(el,earth_radius_km)
    mu=positive(mu_km3_s2,"gravitational parameter")
    a,e=el.semi_major_axis_km,el.eccentricity
    r,x,y,z=_position(el,radians(el.true_anomaly_deg))
    notes=[]
    if e<1e-10:
        notes.append("Circular orbit: perigee direction is arbitrary; argument of latitude is meaningful.")
    if min(el.inclination_deg,180-el.inclination_deg)<1e-10:
        notes.append("Equatorial orbit: ascending node and RAAN individually are undefined; orientation is conventional.")
    lon=degrees(atan2(y,x)) if hypot(x,y)>1e-9 else None
    if lon is None: notes.append("Inertial longitude is undefined at a pole.")
    notes.append("Inertial longitude is not Earth-fixed longitude; no epoch or Earth rotation is modelled.")
    return OrbitalResult(r,a*(1-e),a*(1+e),r-earth_radius_km,2*pi*sqrt(a**3/mu)/60,
                         sqrt(mu*(2/r-1/a)),x,y,z,degrees(asin(max(-1,min(1,z/r)))),lon,tuple(notes))

def orbit_points(el: OrbitalElements, segments: int=180, earth_radius_km: float=EARTH_RADIUS_KM):
    """Closed curve of ECI positions sampled uniformly in true anomaly (not time)."""
    _validate(el,earth_radius_km)
    if type(segments) is not int or not 12<=segments<=720:
        raise ValueError("segments must be an integer between 12 and 720")
    points=[_position(el,2*pi*j/segments)[1:] for j in range(segments)]
    return tuple(points+[points[0]])

def construction_stages(el: OrbitalElements, segments: int=180, earth_radius_km: float=EARTH_RADIUS_KM):
    """Stepwise teaching geometry. The provided a establishes display scale initially;
    the last step interprets this physical scale. Frames are not a propagating orbit.
    """
    _validate(el,earth_radius_km)
    a=el.semi_major_axis_km
    modes=[
        ("RAAN","Orient the line of nodes relative to the inertial X axis.",
         OrbitalElements(el.raan_deg,0,0,0,0,a)),
        ("Inclination","Tilt the orbital plane about the line of nodes.",
         OrbitalElements(el.raan_deg,el.inclination_deg,0,0,0,a)),
        ("Argument of perigee","Orient the perigee reference inside the inclined plane; shape is shown in the next step.",
         OrbitalElements(el.raan_deg,el.inclination_deg,el.argument_of_perigee_deg,0,0,a)),
        ("Eccentricity","Change the shape, with Earth at one focus.",
         OrbitalElements(el.raan_deg,el.inclination_deg,el.argument_of_perigee_deg,el.eccentricity,0,a)),
        ("True anomaly","Place the satellite along the ellipse at the chosen anomaly.",
         el),
        ("Semi-major axis","Interpret the physical size, period, and distances using the selected semi-major axis.",
         el)
    ]
    return tuple(OrbitStage(name,desc,entry,orbit_points(entry,segments,earth_radius_km),
                           _position(entry,radians(entry.true_anomaly_deg))[1:])
                 for name,desc,entry in modes)
