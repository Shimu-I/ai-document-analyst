"""Tabs of the Result page and the faster page renderer of the side-by-side view."""
import io
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT))
import result_tabs  # noqa: E402
from src import compare  # noqa: E402


class TabTests(unittest.TestCase):
    def test_add_does_not_repeat(self):
        self.assertEqual(result_tabs.add([1, 2], [2, 3]), [1, 2, 3])
        self.assertEqual(result_tabs.add([], ["s0"]), ["s0"])

    def test_close_picks_left_neighbour(self):
        self.assertEqual(result_tabs.close([1, 2, 3], 2), ([1, 3], 1))
        self.assertEqual(result_tabs.close([1, 2, 3], 1), ([2, 3], 2))
        self.assertEqual(result_tabs.close([5], 5), ([], None))
        self.assertEqual(result_tabs.close([1, 2], 9), ([1, 2], 1))

    def test_short_name_keeps_extension(self):
        self.assertEqual(result_tabs.short("a.pdf"), "a.pdf")
        s = result_tabs.short("a-very-long-name-for-a-lecture-deck-final-v2.pptx")
        self.assertTrue(s.endswith(".pptx") and len(s) <= 27, s)

    def test_forget_removes_only_that_file(self):
        state = {"cmp_v12": 1, "sel_v12_3": 2, "cmp_v123": 3, "cmp_v1": 4, "tab_active": 12}
        result_tabs.forget(state, "v12")
        self.assertEqual(sorted(state), ["cmp_v1", "cmp_v123", "tab_active"])


class PageJpegTests(unittest.TestCase):
    def test_pages_are_drawn_once_with_progress(self):
        try:
            import pypdfium2 as pdfium
        except ImportError:
            self.skipTest("pypdfium2 missing")
        doc = pdfium.PdfDocument.new()
        for _ in range(3):
            doc.new_page(200, 300)
        buf = io.BytesIO()
        doc.save(buf)
        seen = []
        out = compare.pdf_pages_jpeg(buf.getvalue(), [1, 3], on_page=lambda d, t: seen.append((d, t)))
        self.assertEqual(sorted(out), [1, 3])
        self.assertTrue(all(b[:2] == b"\xff\xd8" for b in out.values()))
        self.assertEqual(seen, [(1, 2), (2, 2)])

    def test_bad_pdf_gives_nothing(self):
        self.assertEqual(compare.pdf_pages_jpeg(b"not a pdf", [1]), {})


if __name__ == "__main__":
    unittest.main()
