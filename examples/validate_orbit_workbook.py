"""Sheet 11 numerical compatibility check; reads local cached workbook values."""
from pathlib import Path
from argparse import ArgumentParser
from examples.validate_scpc_workbook import read_numeric_cells
from src.orbit import OrbitalElements, calculate_orbit

SHEET="11 Ref · Orbital Elements"

def validate(path):
    c=read_numeric_cells(path,SHEET)
    def v(ref):
        if ref not in c: raise ValueError(f"Missing numeric/cached value {ref}")
        return c[ref]
    el=OrbitalElements(*(v(f"D{i}") for i in (5,10,15,20,25,30)))
    r=calculate_orbit(el,v("V27"),v("V28"))
    values=[
        ("Radius (km)",r.radius_km),("Perigee radius (km)",r.perigee_radius_km),
        ("Apogee radius (km)",r.apogee_radius_km),("Altitude (km)",r.altitude_km),
        ("Period (min)",r.period_minutes),("Speed (km/s)",r.velocity_km_s),
        ("ECI X (km)",r.eci_x_km),("ECI Y (km)",r.eci_y_km),("ECI Z (km)",r.eci_z_km),
        ("Geocentric latitude (deg)",r.geocentric_latitude_deg),("Inertial longitude (deg)",r.inertial_longitude_deg)]
    passed=0
    print("P07 — ORBITAL ELEMENTS WORKBOOK COMPATIBILITY VALIDATION")
    print(f'{"Cell":<5} {"Parameter":<28} {"Excel":>13} {"Python":>13}  Result')
    for i,(label,actual) in enumerate(values,15):
        ref=f"V{i}";expected=v(ref)
        ok=actual is not None and abs(actual-expected)<=1e-6
        passed+=ok
        print(f"{ref:<5} {label:<28} {expected:13.6f} {actual if actual is not None else float('nan'):13.6f}  {'PASS' if ok else 'FAIL'}")
    print(f"RESULT: {passed}/{len(values)} PASS (absolute tolerance 1e-6 in displayed units)")
    print("Numerical comparison only. Earth-fixed longitude and time propagation are not modelled.")
    return 0 if passed==len(values) else 1

def main():
    parser=ArgumentParser(description=__doc__);parser.add_argument("workbook",nargs="?");args=parser.parse_args()
    raw=args.workbook or input("Paste the full path to your Excel workbook (then Enter): ")
    try: return validate(Path(raw.strip().strip('"').strip("'")))
    except (OSError,ValueError,KeyError) as e: print("VALIDATION STOPPED:",e);return 2

if __name__=="__main__":raise SystemExit(main())
