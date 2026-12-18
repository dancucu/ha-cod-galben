"""Offline geographical regression tests."""
import json
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components/cod_galben"))
from const import JUDETE
from locality import INDEX, _inside, home_uat


class TestUat(unittest.TestCase):
    def test_reference_points(self):
        for code, lat, lon, name in [
            ("GL", 45.849, 27.434, "Tecuci"),
            ("GL", 45.435, 28.05, "Galați"),
            ("CJ", 46.77, 23.59, "Cluj-Napoca"),
            ("B", 44.43, 26.10, "București"),
            ("IS", 47.16, 27.59, "Iași"),
            ("TM", 45.755, 21.23, "Timișoara"),
            ("CT", 44.18, 28.64, "Constanța"),
            ("BR", 45.435, 28.05, None),
            ("GL", 0, 0, None),
        ]:
            with self.subTest(code=code, name=name):
                self.assertEqual(home_uat(code, lat, lon), name)

    def test_all_counties(self):
        with ZipFile(INDEX) as archive:
            self.assertEqual(set(archive.namelist()), {c + ".json" for c in JUDETE})
            for code in JUDETE:
                transform, records = json.loads(archive.read(code + ".json"))
                for name, (left, bottom, right, top), rings in records:
                    x, y = (left + right) / 2, (bottom + top) / 2
                    if _inside(x, y, rings[0]) and not any(_inside(x, y, h) for h in rings[1:]):
                        lon, lat = [v * s + t for v, s, t in zip(
                            (x, y), transform["scale"], transform["translate"])]
                        self.assertEqual(home_uat(code, lat, lon), name)
                        break
                else:
                    self.fail(code)


if __name__ == "__main__":
    unittest.main()
