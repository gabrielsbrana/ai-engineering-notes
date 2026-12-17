"""Idempotent webhook/API ingestion.

Third-party integrations retry. Without idempotency, a retried webhook creates
duplicate orders, invoices, or messages. This module shows the three pieces
that make ingestion safe:

1. HMAC signature verification (reject forged payloads).
2. Dedupe by event id with a TTL store (process each event once).
3. Exponential backoff with jitter for outbound retries.
"""
import hashlib, hmac, random, time


def sign(secret: bytes, payload: bytes) -> str:
    return hmac.new(secret, payload, hashlib.sha256).hexdigest()


def verify(secret: bytes, payload: bytes, signature: str) -> bool:
    return hmac.compare_digest(sign(secret, payload), signature or "")


class DedupeStore:
    """In-memory dedupe with TTL; swap for Redis/Postgres in production."""

    def __init__(self, ttl_seconds=86400, clock=time.monotonic):
        self.ttl = ttl_seconds
        self.clock = clock
        self.seen = {}

    def claim(self, event_id: str) -> bool:
        """True if this is the first time we see event_id (process it)."""
        now = self.clock()
        self.seen = {k: v for k, v in self.seen.items() if now - v < self.ttl}
        if event_id in self.seen:
            return False
        self.seen[event_id] = now
        return True


def backoff_delay(attempt: int, base=0.5, cap=30.0, rng=random.random) -> float:
    """Exponential backoff with full jitter, capped."""
    ceiling = min(cap, base * (2 ** attempt))
    return rng() * ceiling


def handle_webhook(secret, payload, signature, event_id, store, process):
    """Verify, dedupe, then process exactly once. Returns a status string."""
    if not verify(secret, payload, signature):
        return "rejected:bad-signature"
    if not store.claim(event_id):
        return "duplicate:ignored"
    process(payload)
    return "processed"
