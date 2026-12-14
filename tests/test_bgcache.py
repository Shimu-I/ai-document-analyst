import threading
import time
import unittest

from src.bgcache import BackgroundValue


class BackgroundValueTests(unittest.TestCase):
    def test_slow_function_does_not_block(self):
        gate = threading.Event()
        bv = BackgroundValue(lambda: (gate.wait(5), "real")[1], ttl=60, default="wait", first_wait=0.05)
        t0 = time.perf_counter()
        self.assertEqual(bv.get(), "wait")
        self.assertLess(time.perf_counter() - t0, 1.0)
        gate.set()
        bv._thread and bv._thread.join(2)
        self.assertEqual(bv.get(), "real")

    def test_fast_function_is_returned_on_first_call(self):
        self.assertEqual(BackgroundValue(lambda: 7, ttl=60, default=0).get(), 7)

    def test_old_value_is_served_while_refreshing(self):
        calls = []
        bv = BackgroundValue(lambda: calls.append(1) or len(calls), ttl=0.0, default=0)
        self.assertEqual(bv.get(), 1)
        time.sleep(0.01)
        self.assertEqual(bv.get(), 1)                         # stale value returned at once
        bv._thread and bv._thread.join(2)
        self.assertEqual(bv.get(), 2)

    def test_errors_keep_the_default(self):
        def boom():
            raise OSError("offline")
        self.assertEqual(BackgroundValue(boom, ttl=60, default="d").get(), "d")


if __name__ == "__main__":
    unittest.main()
