import json
import re
import threading
import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from app import make_server, WEB_FILE
from src.application import link_payload, orbit_payload, geometry_payload, MODES

# Match actual defaults in the delivered UI, not workbook or operational data.
def defaults():
    raw=re.search(r'const defaults=({.*?});', WEB_FILE.read_text(encoding='utf-8')).group(1)
    raw=re.sub(r'([\w]+):',r'"\1":',raw).replace("'",'"')
    return json.loads(re.sub(r'(?<=:)\.(?=\d)','0.',raw))

class ApplicationTests(unittest.TestCase):
    def test_all_modes(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                r=link_payload(mode,defaults())
                self.assertTrue(r['valid'])
                self.assertAlmostEqual(r['eb']-r['req'],r['margin'])
    def test_scpc_reference(self):
        self.assertAlmostEqual(link_payload('scpc',defaults())['margin'],19.2614278614,places=7)
    def test_invalid_input(self):
        with self.assertRaises(ValueError): link_payload('scpc',dict(defaults(),power=None))
    def test_return_roles(self):
        r=link_payload('ret',defaults())
        self.assertAlmostEqual(r['tx']['d'],geometry_payload(dict(defaults(),gLat=6,gLon=116))['d'])
    def test_coverage_operating(self):
        s=dict(defaults(),mapBasis='operating',satOBO=0)
        a=link_payload('scov',s)
        s['satOBO']=6
        self.assertEqual(a['per'],link_payload('scov',s)['per'])
    def test_feeder_and_receiver_chain(self):
        r=link_payload('scpc',dict(defaults(),feedBasis='components',rxBasis='chain',satRxBasis='chain'))
        self.assertAlmostEqual(r['feed'],1.5)
    def test_orbit(self):
        data=orbit_payload(dict(a=10000,raan=60,inc=45,arg=30,e=.3,nu=120))
        self.assertEqual(len(data['stages']),6)
        self.assertEqual(len(data['stages'][-1]['points_eci_km']),181)
        self.assertAlmostEqual(data['result']['radius_km'],10705.882352941175)
    def test_invalid_orbit(self):
        with self.assertRaises(ValueError): orbit_payload(dict(a=7000,raan=60,inc=45,arg=30,e=.3,nu=120))
    def test_below_horizon_suppresses_quality(self):
        for m in MODES:
            r=link_payload(m,dict(defaults(),satLon=-30))
            self.assertEqual(r['verdict'],'NOT_VISIBLE')
            for k in ('margin','total','cn','eb','u','d'): self.assertIsNone(r[k])
            self.assertGreater(r['eirp'],0)
    def test_capacity_gate_all_modes(self):
        for m in MODES:
            r=link_payload(m,dict(defaults(),tp=5))
            self.assertFalse(r['fit'])
            self.assertEqual(r['verdict'],'BANDWIDTH_EXCEEDS_TRANSPONDER')
            self.assertIsNone(r.get('margin'))
    def test_occupied_and_transponder_cn(self):
        for m in MODES:
            a=link_payload(m,dict(defaults(),noiseBasis='occupied'))
            b=link_payload(m,dict(defaults(),noiseBasis='transponder'))
            self.assertAlmostEqual(a['nb'],a['bw'])
            self.assertAlmostEqual(b['nb'],36)
            self.assertGreater(a['cn'],b['cn'])
            self.assertAlmostEqual(a['margin'],b['margin'])
            self.assertAlmostEqual(a['total'],b['total'])
    def test_custom_noise_bandwidth(self):
        r=link_payload('scpc',dict(defaults(),noiseBasis='explicit',noise=50))
        self.assertEqual(r['nb'],50)
        self.assertGreater(r['nb'],r['tp'])
    def test_bad_noise_bandwidth(self):
        with self.assertRaisesRegex(ValueError,'Receiver noise bandwidth'):
            link_payload('scpc',dict(defaults(),noiseBasis='explicit',noise=0))
    def test_required_threshold_manual(self):
        a=link_payload('scpc',defaults())
        b=link_payload('scpc',dict(defaults(),mod=8,req=10))
        self.assertEqual(b['req'],10)
        self.assertAlmostEqual(a['margin']-b['margin'],3.5)
    def test_rejected_orbit_preview(self):
        r=orbit_payload(dict(a=7000,raan=60,inc=45,arg=30,e=.6,nu=120,previewInvalid=True))
        self.assertFalse(r['valid'])
        self.assertEqual(r['perigee_radius_km'],2800)
        self.assertGreater(r['minimum_a_km'],7000)
        self.assertEqual(len(r['rejected_points']),181)
        self.assertNotIn('result',r)
    def test_invalid_preview_not_unbounded(self):
        with self.assertRaises(ValueError):
            orbit_payload(dict(a=7000,raan=60,inc=45,arg=30,e=1,nu=120,previewInvalid=True))
    def test_power_validation_label(self):
        with self.assertRaisesRegex(ValueError,'Transmit power'):
            link_payload('scpc',dict(defaults(),power=0))
    def test_geo(self):
        self.assertTrue(geometry_payload(defaults())['visible'])

class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=make_server(0)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.url=f'http://127.0.0.1:{cls.server.server_address[1]}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def get(self,path):
        with urlopen(self.url+path,timeout=5) as r: return r.read()
    def post(self,path,data,extra=None):
        headers={'Content-Type':'application/json',**(extra or {})}
        req=Request(self.url+path,data=json.dumps(data).encode(),headers=headers)
        with urlopen(req,timeout=5) as r: return json.load(r)
    def test_page(self):
        self.assertIn(b'Python engine',self.get('/'))
    def test_health(self):
        self.assertEqual(json.loads(self.get('/api/health'))['status'],'ok')
    def test_calculation(self):
        self.assertTrue(self.post('/api/link',{'mode':'scpc','inputs':defaults()})['valid'])
    def test_reject_invalid(self):
        with self.assertRaises(HTTPError) as cm: self.post('/api/link',{'mode':'scpc','inputs':{}})
        self.addCleanup(cm.exception.close)
        self.assertEqual(cm.exception.code,400)
    def test_reject_external_origin(self):
        with self.assertRaises(HTTPError) as cm: self.post('/api/geometry',defaults(),{'Origin':'https://example.org'})
        self.addCleanup(cm.exception.close)
        self.assertEqual(cm.exception.code,403)
    def test_no_file_access(self):
        with self.assertRaises(HTTPError) as cm: self.get('/src/application.py')
        self.addCleanup(cm.exception.close)
        self.assertEqual(cm.exception.code,404)
