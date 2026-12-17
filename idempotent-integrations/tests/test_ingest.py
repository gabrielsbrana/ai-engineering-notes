import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "src"))
from ingest import sign, verify, DedupeStore, backoff_delay, handle_webhook

SECRET = b"test-secret"

class IngestTest(unittest.TestCase):
    def test_signature_roundtrip_and_tamper(self):
        sig = sign(SECRET, b"{}")
        self.assertTrue(verify(SECRET, b"{}", sig))
        self.assertFalse(verify(SECRET, b"{\"x\":1}", sig))
    def test_duplicate_event_processed_once(self):
        store, calls = DedupeStore(), []
        payload = b"{}"; sig = sign(SECRET, payload)
        self.assertEqual(handle_webhook(SECRET, payload, sig, "evt_1", store, calls.append), "processed")
        self.assertEqual(handle_webhook(SECRET, payload, sig, "evt_1", store, calls.append), "duplicate:ignored")
        self.assertEqual(len(calls), 1)
    def test_bad_signature_never_processes(self):
        calls = []
        self.assertEqual(handle_webhook(SECRET, b"{}", "nope", "evt_2", DedupeStore(), calls.append), "rejected:bad-signature")
        self.assertEqual(calls, [])
    def test_ttl_expiry_allows_reclaim(self):
        now = [0.0]; store = DedupeStore(ttl_seconds=10, clock=lambda: now[0])
        self.assertTrue(store.claim("e")); self.assertFalse(store.claim("e"))
        now[0] = 11.0; self.assertTrue(store.claim("e"))
    def test_backoff_is_capped(self):
        for attempt in range(12):
            self.assertLessEqual(backoff_delay(attempt, rng=lambda: 1.0), 30.0)

if __name__ == "__main__":
    unittest.main()
