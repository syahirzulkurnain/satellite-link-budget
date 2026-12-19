import unittest
from dataclasses import replace
from math import log10
from src.extended import calculate_extended
from src.scpc import SatelliteCoverageEirp, calculate_scpc
from src.receiver import Receiver
from examples.extended_demo import synthetic_cases
from examples.scpc_demo import example_scenario
from src.geometry import geo_geometry

class ExtendedTests(unittest.TestCase):
    def setUp(self): self.cases=synthetic_cases()

    def test_coverage_operating_eirp(self):
        r=calculate_extended(self.cases["SCPC Coverage"])
        self.assertEqual(r.satellite_eirp_dbw,52)
        self.assertEqual(r.satellite_gt_dbk,10)
        self.assertEqual(r.power_share_adjustment_db,0)

    def test_saturated_map_backoff_once(self):
        self.assertEqual(SatelliteCoverageEirp(55,12e9,"saturated",4).operating_eirp_dbw(),51)

    def test_operating_map_rejects_double_obo(self):
        with self.assertRaises(ValueError): SatelliteCoverageEirp(52,12e9,"operating",4).operating_eirp_dbw()

    def test_map_basis_required(self):
        with self.assertRaises(ValueError): SatelliteCoverageEirp(52,12e9,"unknown").operating_eirp_dbw()

    def test_shared_power_fraction(self):
        s=self.cases["Multi-Carrier"];r=calculate_extended(s)
        fraction=r.modem.occupied_bandwidth_hz/s.transponder_bandwidth_hz
        self.assertAlmostEqual(r.carrier_power_fraction,fraction)
        self.assertAlmostEqual(r.power_share_adjustment_db,10*log10(fraction))
        self.assertAlmostEqual(r.satellite_eirp_dbw,r.full_transponder_eirp_dbw+10*log10(fraction))

    def test_mc_occupied_noise_bandwidth(self):
        r=calculate_extended(self.cases["Multi-Carrier"])
        self.assertAlmostEqual(r.receiver_noise_bandwidth_hz,r.modem.occupied_bandwidth_hz)

    def test_mc_explicit_noise_bandwidth_does_not_change_carrier_power(self):
        s=self.cases["MC Coverage"];a=calculate_extended(s);b=calculate_extended(replace(s,receiver_noise_bandwidth_hz=36e6))
        self.assertAlmostEqual(a.satellite_eirp_dbw,b.satellite_eirp_dbw)
        self.assertAlmostEqual(a.available_ebn0_db,b.available_ebn0_db)

    def test_invalid_overoccupied_carrier(self):
        with self.assertRaises(ValueError): calculate_extended(replace(self.cases["Multi-Carrier"],transponder_bandwidth_hz=1e6))

    def test_return_roles(self):
        s=self.cases["MC Return"];r=calculate_extended(s)
        self.assertEqual(r.direction,"return")
        self.assertAlmostEqual(r.uplink_geometry.slant_range_km,geo_geometry(s.transmitting_station,s.satellite).slant_range_km)
        self.assertAlmostEqual(r.downlink_geometry.slant_range_km,geo_geometry(s.receiving_station,s.satellite).slant_range_km)
        self.assertAlmostEqual(r.transmitting_station.operating_power_dbw,10*log10(20))
        self.assertEqual(r.satellite_gt_dbk,9)
        self.assertEqual(r.full_transponder_eirp_dbw,52)

    def test_coverage_gt_change(self):
        s=self.cases["MC Coverage"];a=calculate_extended(s)
        b=calculate_extended(replace(s,satellite_receiver=Receiver(specified_gt_dbk=7)))
        self.assertAlmostEqual(a.uplink_cn0_dbhz-b.uplink_cn0_dbhz,3)
        self.assertAlmostEqual(a.downlink_cn0_dbhz,b.downlink_cn0_dbhz)

    def test_legacy_SCPC_still_compatible(self):
        r=calculate_scpc(example_scenario())
        self.assertAlmostEqual(r.satellite_eirp_dbw,r.full_transponder_eirp_dbw)
        self.assertAlmostEqual(r.link_margin_db,19.245,places=2)

if __name__ == "__main__":
    unittest.main()
