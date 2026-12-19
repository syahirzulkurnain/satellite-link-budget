import unittest
from dataclasses import replace
from math import hypot, pi, sqrt
from src.orbit import OrbitalElements, calculate_orbit, orbit_points, construction_stages, EARTH_MU_KM3_S2

class OrbitTests(unittest.TestCase):
    def setUp(self): self.el=OrbitalElements(75,35,40,.2,100,11000)

    def test_radius_equation(self):
        r=calculate_orbit(self.el)
        self.assertAlmostEqual(hypot(r.eci_x_km,r.eci_y_km,r.eci_z_km),r.radius_km)

    def test_perigee(self):
        r=calculate_orbit(replace(self.el,true_anomaly_deg=0))
        self.assertAlmostEqual(r.radius_km,8800)

    def test_apogee(self):
        r=calculate_orbit(replace(self.el,true_anomaly_deg=180))
        self.assertAlmostEqual(r.radius_km,13200)

    def test_period_invariant(self):
        a=calculate_orbit(self.el)
        b=calculate_orbit(replace(self.el,raan_deg=20,inclination_deg=60,argument_of_perigee_deg=90,true_anomaly_deg=220,eccentricity=.1))
        self.assertAlmostEqual(a.period_minutes,b.period_minutes)

    def test_circular_equatorial(self):
        el=OrbitalElements(0,0,0,0,90,10000);r=calculate_orbit(el)
        self.assertAlmostEqual(r.eci_x_km,0,places=8)
        self.assertAlmostEqual(r.eci_y_km,10000)
        self.assertAlmostEqual(r.eci_z_km,0)
        self.assertAlmostEqual(r.velocity_km_s,sqrt(EARTH_MU_KM3_S2/10000))
        self.assertAlmostEqual(r.period_minutes,2*pi*sqrt(10000**3/EARTH_MU_KM3_S2)/60)
        self.assertTrue(any("Circular" in x for x in r.notes))

    def test_polar_longitude(self):
        r=calculate_orbit(OrbitalElements(0,90,0,0,90,10000))
        self.assertIsNone(r.inertial_longitude_deg)
        self.assertAlmostEqual(r.geocentric_latitude_deg,90)

    def test_equatorial_orientation(self):
        r=calculate_orbit(OrbitalElements(90,0,0,0,0,10000))
        self.assertAlmostEqual(r.eci_y_km,10000)
        self.assertTrue(any("Equatorial" in x for x in r.notes))

    def test_invalid_eccentricity(self):
        for e in [-.1,1,1.2]:
            with self.assertRaises(ValueError): calculate_orbit(replace(self.el,eccentricity=e))

    def test_earth_collision(self):
        with self.assertRaises(ValueError): calculate_orbit(replace(self.el,eccentricity=.6))

    def test_invalid_angles(self):
        for kw in [{"raan_deg":360},{"inclination_deg":181},{"true_anomaly_deg":-1}]:
            with self.assertRaises(ValueError): calculate_orbit(replace(self.el,**kw))

    def test_curve_closes(self):
        p=orbit_points(self.el,72)
        self.assertEqual(len(p),73);self.assertEqual(p[0],p[-1])

    def test_curve_lies_outside_earth(self):
        self.assertGreaterEqual(min(hypot(*point) for point in orbit_points(self.el)),8800-1e-8)

    def test_stages_final_position(self):
        stages=construction_stages(self.el,72);r=calculate_orbit(self.el)
        self.assertEqual(len(stages),6)
        self.assertEqual(stages[-1].satellite_eci_km,(r.eci_x_km,r.eci_y_km,r.eci_z_km))
        self.assertEqual(stages[-1].points_eci_km,orbit_points(self.el,72))

    def test_invalid_sample_count(self):
        with self.assertRaises(ValueError): orbit_points(self.el,1)

if __name__=="__main__": unittest.main()
