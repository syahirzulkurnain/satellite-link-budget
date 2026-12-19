import json
import math
import threading
import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from app import make_server
from src.calculators import CATALOG, catalog_payload, calculator_payload
from src.application import geometry_payload, link_payload
from src.antenna import dish_gain_dbi
from src.modem import modem_rates, Modem

def inputs(key):
    return {f['key']:f['default'] for f in CATALOG[key]['fields']}
def calc(key,**kw):
    return calculator_payload(key,{**inputs(key),**kw})['results']
def value(key,i=0,**kw):
    return calc(key,**kw)[i]['value']

class CalculatorTests(unittest.TestCase):
    def test_all_29_default_examples(self):
        self.assertEqual(len(CATALOG),29)
        for card in catalog_payload():
            with self.subTest(card=card['id']):
                result=calc(card['id'])
                self.assertEqual(len(result),len(card['outputs']))
                self.assertTrue(card['formulas'])
                for row in result:
                    self.assertTrue(row['working'])
                    self.assertTrue(not isinstance(row['value'],(int,float)) or math.isfinite(row['value']))
    def test_every_calculator_rejects_missing_input(self):
        for key in CATALOG:
            with self.subTest(key=key):
                with self.assertRaises(ValueError): calculator_payload(key,{})
    def test_every_calculator_rejects_bool(self):
        for key in CATALOG:
            with self.subTest(key=key):
                vals=inputs(key);vals[next(iter(vals))]=True
                with self.assertRaises(ValueError): calculator_payload(key,vals)
    def test_power_reference(self):
        self.assertAlmostEqual(value('power',w=1),0)
        self.assertAlmostEqual(value('power',1,w=.001),0)
        self.assertAlmostEqual(value('dbm',1,p=30),1)
        self.assertAlmostEqual(value('dbw',p=0),1)
    def test_gain_formula_and_sensitivity(self):
        self.assertAlmostEqual(value('gain',1),41.7029668037)
        self.assertAlmostEqual(value('gain',1,d=2.4)-value('gain',1),20*math.log10(2))
    def test_wavelength_hpbw(self):
        self.assertAlmostEqual(value('wavelength'),299792458/12e9)
        self.assertAlmostEqual(value('hpbw'),70*(299792458/11.7e9)/1.2)
    def test_feeder(self):
        self.assertAlmostEqual(value('feeder'),1.5)
        with self.assertRaises(ValueError): value('feeder',count=1.5)
    def test_eirp_and_obo(self):
        self.assertAlmostEqual(value('op_power'),19)
        self.assertAlmostEqual(value('eirp'),66.69)
    def test_fspl_reference(self):
        self.assertAlmostEqual(value('fspl'),206.5733697153)
    def test_noise_chain_reference_plane(self):
        L=10**(.3/10)
        self.assertAlmostEqual(value('temperature',1),80+(L-1)*290+L*45)
        self.assertAlmostEqual(value('nf',nf=0),0)
        self.assertAlmostEqual(value('gt'),45.37-10*math.log10(150))
    def test_carrier_sharing(self):
        self.assertAlmostEqual(value('share',1,b=36),0)
        with self.assertRaises(ValueError): value('share',b=37)
    def test_noise_bandwidth_invariance(self):
        self.assertAlmostEqual(value('cn',b=10)-value('cn',b=20),10*math.log10(2))
    def test_combine_equal(self):
        self.assertAlmostEqual(value('combined_cn0',u=100,d=100),100-10*math.log10(2))
        self.assertAlmostEqual(value('combined_cn',u=20,d=20),20-10*math.log10(2))
    def test_modem_stages_match_shared_engine(self):
        r=modem_rates(Modem(8e6,4,.75,.95,.98,.2,.05))
        gross=value('gross')
        sym=value('symbols',r=gross)
        occ=value('occupied',r=sym)
        self.assertAlmostEqual(gross,r.gross_rate_bps/1e6)
        self.assertAlmostEqual(sym,r.symbol_rate_baud/1e6)
        self.assertAlmostEqual(occ,r.occupied_bandwidth_hz/1e6)
        self.assertAlmostEqual(value('allocated',b=occ),r.allocated_bandwidth_hz/1e6)
        with self.assertRaises(ValueError): value('bits',m=3)
    def test_geometry_matches_lab(self):
        r=geometry_payload(dict(gLat=4,gLon=102,satLon=100,alt=35786))
        self.assertAlmostEqual(value('geometry',2),r['d'])
        self.assertAlmostEqual(value('geometry',3),r['el'])
        self.assertEqual(value('geometry',5,slon=-30),'Blocked / at horizon')
    def test_zenith_and_orbit(self):
        self.assertIsNone(value('geometry',4,lat=0,lon=100,slon=100))
        self.assertAlmostEqual(value('orbit'),10705.882352941176)
        with self.assertRaises(ValueError): value('orbit',a=7000,e=.6)
    def test_margin_manual(self):
        self.assertAlmostEqual(value('margin'),19.26)
        self.assertEqual(value('margin',1,a=5,r=6),'NEGATIVE')
    def test_invalid_values(self):
        for key,kw in [('gain',{'eta':1.1}),('fspl',{'d':0}),('cn',{'b':0}),('wavelength',{'f':0}),('power',{'w':-1}),('gross',{'fec':0}),('occupied',{'a':1.2}),('orbit',{'e':1})]:
            with self.subTest(key=key), self.assertRaises(ValueError): calc(key,**kw)
    def test_geometry_range_labels(self):
        with self.assertRaisesRegex(ValueError,'Satellite longitude'):
            geometry_payload(dict(gLat=4,gLon=102,satLon=400,alt=35786))

    def test_named_propagation_losses(self):
        for key,label in [('a','Atmospheric'),('r','Rain'),('p','Polarisation'),('t','Pointing')]:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError,label):
                calc('losses',**{key:-1})
    def test_named_bandwidth_quantities(self):
        with self.assertRaisesRegex(ValueError,r'Symbol rate \(MBaud\)'):
            calc('occupied',r=0)
        with self.assertRaisesRegex(ValueError,r'Occupied bandwidth \(MHz\)'):
            calc('allocated',b=0)
    def test_named_linear_quantities(self):
        for key,kw,label in [('power',{'w':0},'Power'),('op_power',{'w':-1},'Saturated power'),('gt',{'t':0},'System temperature')]:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError,label):
                calc(key,**kw)
    def test_calculator_geometry_range_labels(self):
        for kw,label in [({'lat':91},'Station latitude'),({'lon':181},'Station longitude'),({'slon':181},'Satellite longitude'),({'h':0},'Satellite altitude')]:
            with self.subTest(kw=kw), self.assertRaisesRegex(ValueError,label):
                calc('geometry',**kw)
    def test_geometry_negative_squared_parentheses(self):
        working=calc('geometry')[3]['working']
        self.assertRegex(working,r'\(\-\d+(?:\.\d+)?\)²')
    def test_unambiguous_reference_symbols(self):
        self.assertIn('R_sym',CATALOG['symbols']['formulas'][0])
        self.assertIn('r_sat',CATALOG['geometry']['formulas'][2])
        self.assertIn('numeric dB correction',calc('cn0')[0]['unit'])
        self.assertAlmostEqual(value('cn0'),-10*math.log10(1.380649e-23))
    def test_presentation_precision_not_engine_rounding(self):
        self.assertIn('approx.',calc('hpbw')[0]['label'])
        self.assertAlmostEqual(value('hpbw'),70*(299792458/11.7e9)/1.2,places=12)
        self.assertNotIn('41.7029668',calc('gain')[1]['working'])

class CalculatorHTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=make_server(0);cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.url=f'http://127.0.0.1:{cls.server.server_address[1]}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def post(self,path,data):
        req=Request(self.url+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
        with urlopen(req,timeout=5) as r: return json.load(r)
    def test_catalog_http(self):
        self.assertEqual(len(self.post('/api/calculators',{})),29)
    def test_calculator_http(self):
        self.assertAlmostEqual(self.post('/api/calculator',{'id':'gain','inputs':inputs('gain')})['results'][1]['value'],41.7029668037)
    def test_invalid_calculator_http(self):
        with self.assertRaises(HTTPError) as cm: self.post('/api/calculator',{'id':'nonexistent','inputs':{}})
        self.addCleanup(cm.exception.close);self.assertEqual(cm.exception.code,400)
    def test_invalid_numeric_http(self):
        with self.assertRaises(HTTPError) as cm: self.post('/api/calculator',{'id':'power','inputs':{'w':0}})
        self.addCleanup(cm.exception.close);self.assertEqual(cm.exception.code,400)
