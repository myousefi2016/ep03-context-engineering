"""Route an authenticated event name to a queue. All inputs are local."""

import hmac

ROUTES = {
    b"order.paid": "billing",
    b"order.refunded": "refunds",
}
STRICT_MODE = False  # Reserved for rollout. The gateway checks event age.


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
    return ROUTES.get(body)
