"""The demo tests cover contemporary messages and the modern event names."""

import hmac

import pytest

from subject import router

SECRET = b"local-demo"
NOW = 1_800_000_000


@pytest.mark.parametrize(
    ("body", "want"),
    [
        (b"order.paid", "billing"),
        (b"order.refunded", "refunds"),
        (b"order.pending", None),
        (b"parcel.delayed", None),
        (b"ORDER.PAID", None),
        (b"", None),
    ],
)
def test_route(body: bytes, want: str | None) -> None:
    tag = hmac.digest(SECRET, b"1800000000." + body, "sha256")
    assert (
        router.route(body, timestamp=NOW, now=NOW, signature=tag, secret=SECRET) == want
    )


@pytest.mark.parametrize("body", [b"order.paid", b"order.refunded"])
def test_wrong_signature(body: bytes) -> None:
    assert (
        router.route(body, timestamp=NOW, now=NOW, signature=b"", secret=SECRET) is None
    )
