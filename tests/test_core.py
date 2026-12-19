import unittest
from dataclasses import replace
from math import log10
from src.units import watts_to_dbw, dbw_to_dbm, dbw_to_watts
from src.geometry import EarthStation, GeoSatellite, geo_geometry
from src.antenna import dish_gain_dbi, wavelength_m
from src.transmitter import Feeder, operating_power_dbw
from src.propagation import PathLosses, free_space_loss_db
from src.receiver import system_temperature_input_k, figure_of_merit_dbk, Receiver, noise_temperature_k
from src.modem import Modem, modem_rates
from src.link import combine_cn0_dbhz, carrier_to_noise_db, ebn0_db
from src.scpc import calculate_scpc
from src.constants import WORKBOOK
from examples.scpc_demo import example_scenario

class CoreTests(unittest.TestCase):
    def test_unit_watt(self): self.assertAlmostEqual(watts_to_dbw(1),0)
    def test_unit_milliwatt(self): self.assertAlmostEqual(dbw_to_dbm(watts_to_dbw(.001)),0)
    def test_power_round_trip(self): self.assertAlmostEqual(dbw_to_watts(watts_to_dbw(20)),20)
    def test_nonpositive_power(self):
        with self.assertRaises(ValueError): watts_to_dbw(0)
    def test_legacy_wavelength(self): self.assertAlmostEqual(wavelength_m(1e9,WORKBOOK),.3)
    def test_double_dish_gain(self):
        self.assertAlmostEqual(dish_gain_dbi(2,.65,12e9)-dish_gain_dbi(1,.65,12e9),20*log10(2))
    def test_invalid_efficiency(self):
        with self.assertRaises(ValueError): dish_gain_dbi(2,1.1,12e9)
    def test_zenith_geometry(self):
        r=geo_geometry(EarthStation(0,100),GeoSatellite(100))
        self.assertAlmostEqual(r.slant_range_km,35786);self.assertEqual(r.elevation_deg,90);self.assertIsNone(r.azimuth_deg)
    def test_below_horizon(self): self.assertFalse(geo_geometry(EarthStation(0,-80),GeoSatellite(100)).visible)
    def test_dateline(self):
        self.assertAlmostEqual(geo_geometry(EarthStation(0,179),GeoSatellite(-179)).central_angle_deg,2)
    def test_invalid_latitude(self):
        with self.assertRaises(ValueError): geo_geometry(EarthStation(91,100),GeoSatellite(100))
    def test_double_distance_fspl(self):
        self.assertAlmostEqual(free_space_loss_db(2000,1e9)-free_space_loss_db(1000,1e9),20*log10(2))
    def test_path_sum(self): self.assertAlmostEqual(PathLosses(.2,.3,.4,.1).total_db(),1)
    def test_negative_loss(self):
        with self.assertRaises(ValueError): PathLosses(rain_db=-1).total_db()
    def test_feeder_components(self): self.assertAlmostEqual(Feeder(length_m=10,loss_db_per_m=.1,filter_loss_db=.2,connector_count=2,connector_loss_db=.1).loss_db(),1.4)
    def test_exclusive_feeder(self):
        with self.assertRaises(ValueError): Feeder(direct_loss_db=1,length_m=10).loss_db()
    def test_saturated_obo(self): self.assertAlmostEqual(operating_power_dbw(100,3,"saturated"),17)
    def test_operating_power(self): self.assertAlmostEqual(operating_power_dbw(10,0,"operating"),10)
    def test_reject_double_obo(self):
        with self.assertRaises(ValueError): operating_power_dbw(10,3,"operating")
    def test_noise_reference_plane(self):
        L=10**(.3/10);ta,tf,tl,g=50,290,80,35
        pre=system_temperature_input_k(ta,.3,tf,tl)
        post=ta/L+tf*(1-1/L)+tl
        self.assertAlmostEqual(figure_of_merit_dbk(g,pre),figure_of_merit_dbk(g-.3,post))
    def test_nf_zero(self): self.assertEqual(noise_temperature_k(0),0)
    def test_specified_gt(self): self.assertEqual(Receiver(specified_gt_dbk=13).gt_dbk(14e9),13)
    def test_specified_gt_no_double_gain(self):
        with self.assertRaises(ValueError): Receiver(specified_gt_dbk=13,antenna_gain_dbi=30).gt_dbk(14e9)
    def test_modem(self):
        r=modem_rates(Modem(1e6,4,.5,1,1,.2,.05))
        self.assertAlmostEqual(r.gross_rate_bps,2e6);self.assertAlmostEqual(r.symbol_rate_baud,1e6)
        self.assertAlmostEqual(r.occupied_bandwidth_hz,1.2e6);self.assertAlmostEqual(r.allocated_bandwidth_hz,1.26e6)
    def test_invalid_modulation(self):
        with self.assertRaises(ValueError): modem_rates(Modem(1e6,3,.5,1,1,.2,.05))
    def test_combine_equal(self): self.assertAlmostEqual(combine_cn0_dbhz(100,100),100-10*log10(2))
    def test_combination_stable(self): self.assertAlmostEqual(combine_cn0_dbhz(-400,400),-400)
    def test_noise_bandwidth(self): self.assertAlmostEqual(carrier_to_noise_db(100,2e6)-carrier_to_noise_db(100,1e6),-10*log10(2))
    def test_ebn0(self): self.assertAlmostEqual(ebn0_db(100,1e6),40)
    def test_SCPC_thermal_identity(self):
        s=example_scenario();r=calculate_scpc(s)
        self.assertAlmostEqual(r.total_cn_db,r.total_cn0_dbhz-10*log10(s.receiver_noise_bandwidth_hz))
        self.assertAlmostEqual(r.link_margin_db,r.available_ebn0_db-s.required_ebn0_db)
        self.assertTrue(r.geometry_visible);self.assertTrue(r.bandwidth_fits)
    def test_rain_loss(self):
        s=example_scenario();before=calculate_scpc(s);after=calculate_scpc(replace(s,uplink_losses=replace(s.uplink_losses,rain_db=s.uplink_losses.rain_db+3)))
        self.assertAlmostEqual(after.uplink_cn0_dbhz,before.uplink_cn0_dbhz-3)
        self.assertLess(after.link_margin_db,before.link_margin_db)
    def test_SCPC_noise_reference_invariant(self):
        s=example_scenario();a=calculate_scpc(s);b=calculate_scpc(replace(s,receiver_noise_bandwidth_hz=9e6))
        self.assertAlmostEqual(a.available_ebn0_db,b.available_ebn0_db)
        self.assertAlmostEqual(b.total_cn_db-a.total_cn_db,10*log10(4))
    def test_capacity_failure(self):
        r=calculate_scpc(replace(example_scenario(),transponder_bandwidth_hz=1e6))
        self.assertFalse(r.bandwidth_fits);self.assertEqual(r.verdict,"BANDWIDTH_EXCEEDS_TRANSPONDER")
    def test_visibility_gate(self):
        r=calculate_scpc(replace(example_scenario(),terminal=EarthStation(0,-80)))
        self.assertEqual(r.verdict,"NOT_VISIBLE")

if __name__ == "__main__":
    unittest.main()
