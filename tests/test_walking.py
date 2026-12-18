import json
import re
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from walking_route.core import DEMO_INPUT, plan_route
from walking_route.server import Handler
from walking_route.web import PAGE_HTML


class CoreTest(unittest.TestCase):
    def test_demo_numbers(self):
        r = plan_route(DEMO_INPUT)
        self.assertAlmostEqual(r["total_km"], 3.05, places=2)
        self.assertAlmostEqual(r["total_min"], 41.6, delta=0.6)
        self.assertAlmostEqual(r["shade_pct"], 66.7, delta=0.6)
        self.assertEqual(r["max_rest_gap_m"], 2000)
        self.assertIn("long_no_rest", r["warnings"])
        self.assertIn("steep", r["warnings"])
        self.assertIn("no_sidewalk", r["warnings"])

    def test_validation(self):
        with self.assertRaises(ValueError):
            plan_route({"pace_kmh": 0, "segments": DEMO_INPUT["segments"]})
        with self.assertRaises(ValueError):
            plan_route({"pace_kmh": 4.8, "segments": []})

    def test_flat_route_no_warnings(self):
        r = plan_route({"pace_kmh": 5, "segments": [
            {"name": "Park", "distance_m": 800, "shade_pct": 80, "lighting": 5,
              "sidewalk": True, "slope_pct": 0, "rest_stop": True}]})
        self.assertEqual(r["warnings"], [])
        self.assertGreater(r["route_score"], 80)


class WebTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as res:
            return res.status, res.read().decode("utf-8")

    def test_health_and_demo(self):
        status, body = self.get("/api/health")
        self.assertEqual(status, 200)
        health = json.loads(body)
        self.assertEqual(health["agente"], "ara1806")
        self.assertEqual(health["porta"], 18060)
        status, body = self.get("/api/demo")
        self.assertEqual(json.loads(body)["total_km"], 3.05)

    def test_post_plan(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/plan",
            data=json.dumps({"pace_kmh": 5.5}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as res:
            self.assertEqual(res.status, 200)
            self.assertIn("segments", json.loads(res.read()))


class I18nTest(unittest.TestCase):
    def test_page_selector_and_dictionaries(self):
        for needle in ('data-lang="en"', 'data-lang="pt"', 'data-lang="es"',
                       "localStorage", "ara1806-lang"):
            self.assertIn(needle, PAGE_HTML)
        dicts = {}
        for lang, body in re.findall(r'"(en|pt|es)":\{([^}]*)\}', PAGE_HTML):
            dicts[lang] = set(re.findall(r'"([A-Za-z_0-9]+)":', body))
        self.assertEqual(set(dicts), {"en", "pt", "es"})
        self.assertEqual(dicts["en"], dicts["pt"])
        self.assertEqual(dicts["en"], dicts["es"])

    def test_readmes_linked(self):
        files = ["README.md", "README.pt-BR.md", "README.es.md"]
        for name in files:
            text = (ROOT / name).read_text(encoding="utf-8")
            for other in files:
                if other != name:
                    self.assertIn(other, text)


if __name__ == "__main__":
    unittest.main()
