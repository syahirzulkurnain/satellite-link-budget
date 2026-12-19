"""Synthetic orbital teaching demo: python -m examples.orbit_demo."""
from src.orbit import OrbitalElements, calculate_orbit, orbit_points, construction_stages

def main():
    # Generic teaching orbit, unrelated to a tracked spacecraft.
    el=OrbitalElements(75,35,40,.2,100,11000)
    r=calculate_orbit(el)
    print("ORBITAL MECHANICS LAB — SYNTHETIC TWO-BODY CASE")
    for label,value,unit in [
        ("Radius",r.radius_km,"km"),("Perigee radius",r.perigee_radius_km,"km"),
        ("Apogee radius",r.apogee_radius_km,"km"),("Current altitude",r.altitude_km,"km"),
        ("Orbital period",r.period_minutes,"min"),("Orbital speed",r.velocity_km_s,"km/s"),
        ("ECI X",r.eci_x_km,"km"),("ECI Y",r.eci_y_km,"km"),("ECI Z",r.eci_z_km,"km"),
        ("Geocentric latitude",r.geocentric_latitude_deg,"deg"),("Inertial longitude",r.inertial_longitude_deg,"deg")]:
        print(f"{label:24s} {value:12.4f} {unit}" if value is not None else f"{label}: undefined")
    print(f"Closed 3D curve: {len(orbit_points(el))} positions")
    print("Construction stages:", " -> ".join(stage.name for stage in construction_stages(el)))
    print(*r.notes,sep="\n")

if __name__=="__main__": main()
