import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from app import BRAND_DIR, BRAND_ROUTES, make_server, VERSION

class BrandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=make_server(0)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.url=f'http://127.0.0.1:{cls.server.server_address[1]}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def test_header_and_favicon_link(self):
        with urlopen(self.url,timeout=5) as r:
            page=r.read().decode()
        self.assertIn(f'<title>SatLink Lab · V{VERSION}</title>',page)
        self.assertIn('href="/favicon.ico"',page)
        self.assertIn('src="/brand/mark.png"',page)
        self.assertIn('id="aboutBtn"',page)
    def test_health_version(self):
        with urlopen(self.url+'/api/health',timeout=5) as r: data=json.load(r)
        self.assertEqual(data['version'],VERSION)
        self.assertEqual(data['product'],'SatLink Lab')
    def test_allowlisted_brand_assets(self):
        for route,(filename,mime) in BRAND_ROUTES.items():
            with self.subTest(route=route):
                with urlopen(self.url+route,timeout=5) as r:
                    self.assertEqual(r.headers.get_content_type(),mime)
                    self.assertEqual(r.read(),(BRAND_DIR/filename).read_bytes())
    def test_no_arbitrary_asset_access(self):
        for route in ['/assets/branding/README.md','/brand/../src/application.py','/brand/','/brand/logo.png']:
            with self.subTest(route=route):
                with self.assertRaises(HTTPError) as cm: urlopen(self.url+route,timeout=5)
                self.addCleanup(cm.exception.close)
                self.assertEqual(cm.exception.code,404)
    def test_external_origin_rejected(self):
        req=Request(self.url+'/brand/mark.png',headers={'Origin':'https://example.org'})
        with self.assertRaises(HTTPError) as cm: urlopen(req,timeout=5)
        self.addCleanup(cm.exception.close);self.assertEqual(cm.exception.code,403)
