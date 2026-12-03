from threading import Thread
from unittest import TestCase
from urllib.error import HTTPError
from urllib.request import urlopen
from xml.etree import ElementTree

from demo import GAMES, make_server


class DemoTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(0)
        cls.worker = Thread(target=cls.server.serve_forever)
        cls.worker.start()
        cls.base = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join()

    def fetch(self, path):
        with urlopen(self.base + path, timeout=5) as response:
            self.assertEqual(response.status, 200)
            return response.read().decode(), response.headers

    def test_overview(self):
        body, headers = self.fetch('/')
        for text in ('Signal Orchard', 'Next on your shelf', 'Worth tracking down', 'Synthetic demo'):
            self.assertIn(text, body)
        self.assertIn("default-src 'none'", headers['Content-Security-Policy'])

    def test_library_search(self):
        body = self.fetch('/library?q=moth')[0]
        self.assertIn('Midnight Mothline', body)
        self.assertNotIn('Amber Relay 77', body)
        self.assertIn('&lt;demo&gt;', self.fetch('/library?q=%3Cdemo%3E')[0])

    def test_discover(self):
        body = self.fetch('/discover')[0]
        self.assertIn('Static Drift Club', body)
        self.assertNotIn('Signal Orchard', body)

    def test_detail_and_art(self):
        for game in GAMES:
            self.assertIn(game['title'], self.fetch('/game/' + game['id'])[0])
            content, headers = self.fetch('/art/' + game['art'])
            self.assertEqual(headers.get_content_type(), 'image/svg+xml')
            self.assertEqual(ElementTree.fromstring(content).get('width'), '300')
        self.assertEqual(self.fetch('/style.css')[1].get_content_type(), 'text/css')

    def test_unlisted_routes_are_not_served(self):
        for path in ('/savesync', '/demo.py', '/.git/config', '/game/unknown'):
            with self.assertRaises(HTTPError) as exc:
                self.fetch(path)
            self.assertEqual(exc.exception.code, 404)
            exc.exception.close()
