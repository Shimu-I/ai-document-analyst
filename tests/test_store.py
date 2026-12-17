"""Saved results: kept on disk, opened again, removed with the history."""
import os
import tempfile
import unittest
from pathlib import Path

from src import history, service, store


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.environ.get("HISTORY_DB")
        os.environ["HISTORY_DB"] = str(Path(self.tmp.name) / "h.db")

    def tearDown(self):
        if self.old is None:
            os.environ.pop("HISTORY_DB", None)
        else:
            os.environ["HISTORY_DB"] = self.old
        self.tmp.cleanup()

    def _result(self):
        r = service.process(b"# Title\n\nHello world\n\n## References\n\n[1] x\n", "note.md")
        r["_assets"] = {"p.png": b"\x89PNG-bytes"}
        return r

    def test_record_returns_an_id_and_round_trip(self):
        data = b"# Title\n\nHello world\n\n## References\n\n[1] x\n"
        r = self._result()
        rid = history.record_success(r, len(data))
        self.assertIsInstance(rid, int)
        self.assertTrue(store.save(rid, r, data))
        self.assertEqual(store.ids(), {rid})
        back = store.load(rid)
        self.assertEqual(back["markdown"], r["markdown"])
        self.assertEqual(back["markdown_filename"], r["markdown_filename"])
        self.assertEqual(back["analysis"]["summary"], r["analysis"]["summary"])
        self.assertEqual(back["_assets"], {"p.png": b"\x89PNG-bytes"})
        self.assertEqual(back["_orig"], data)
        self.assertEqual(back["_id"], rid)

    def test_large_original_is_not_copied(self):
        r = self._result()
        rid = history.record_success(r, 1)
        big = b"x" * (store.MAX_ORIGINAL + 1)
        store.save(rid, r, big)
        self.assertNotIn("_orig", store.load(rid))

    def test_missing_result_is_none(self):
        self.assertIsNone(store.load(999))

    def test_clearing_history_removes_saved_results(self):
        r = self._result()
        rid = history.record_success(r, 1)
        store.save(rid, r, b"x")
        history.clear()
        self.assertEqual(store.ids(), set())
        self.assertFalse(store.root().exists())

    def test_delete_one(self):
        r = self._result()
        a, b = history.record_success(r, 1), history.record_success(r, 1)
        store.save(a, r)
        store.save(b, r)
        store.delete(a)
        self.assertEqual(store.ids(), {b})


if __name__ == "__main__":
    unittest.main()
