"""Route an authenticated event name to a queue. All inputs are local."""

import hmac


def route(
    body: bytes,
    *,
    timestamp: int,
    signature: bytes,
    secret: bytes,
    now: int,
) -> str | None:
    message = str(timestamp).encode("ascii") + b"." + body
    expected = hmac.digest(secret, message, "sha256")
    if not hmac.compare_digest(expected, signature):
        return None
    if abs(timestamp - now) > 300:
        return None
    if body in (b"order.paid", b"invoice.paid"):
        return "billing"
    if body == b"order.refunded":
        return "refunds"
    return None
