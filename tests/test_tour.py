"""The interactive guide: every task has steps, every step has text and a picture, targets exist, wording is impersonal."""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
import tour  # noqa: E402


class TourTests(unittest.TestCase):
    def test_structure(self):
        self.assertGreaterEqual(len(tour.TASKS), 4)
        ids = [t["id"] for t in tour.TASKS]
        self.assertEqual(len(ids), len(set(ids)))
        for t in tour.TASKS:
            self.assertGreaterEqual(len(t["steps"]), 3, t["id"])
            for title, points, kind, part, target, label in t["steps"]:
                self.assertTrue(title and points and label)
                self.assertTrue((ROOT / "app" / target).exists(), target)
                html = tour.mock(kind, part)
                self.assertNotEqual(html, '<div class="mk"></div>', kind)
                self.assertNotIn("\n\n", html)

    def test_marked_part_is_outlined(self):
        self.assertIn("hl", tour.mock("pages"))
        self.assertIn("hl", tour.mock("view"))
        self.assertIn("hl", tour.mock("tabs", "strip"))
        self.assertNotIn('class="hl"', tour.mock("tabs", ""))

    def test_no_second_person(self):
        text = " ".join(t["label"] + t["blurb"] + " ".join(s[0] + " ".join(s[1]) for s in t["steps"]) for t in tour.TASKS)
        self.assertIsNone(re.search(r"\b(you|your|yours|yourself)\b", text, re.I))



class LogoTests(unittest.TestCase):
    def test_logo_is_inline_svg_and_favicon_exists(self):
        import brand
        self.assertTrue(brand.LOGO_SVG.startswith("<svg") and brand.LOGO_SVG.endswith("</svg>"))
        self.assertNotIn("\n\n", brand.LOGO_SVG)
        icon = ROOT / "app" / "assets" / "logo.png"
        self.assertTrue(icon.exists() and icon.read_bytes()[:4] == b"\x89PNG")


if __name__ == "__main__":
    unittest.main()
