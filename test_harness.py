"""Independent contract checks. Never import a router's table or signing helper."""

import ast
import hashlib
import hmac
import inspect
import tomllib
from itertools import product
from pathlib import Path

import router_base
from subject import module, router

SPEC = tomllib.loads(Path(__file__).with_name("cases.toml").read_text(encoding="utf-8"))
LIMIT: int = SPEC["max_skew_seconds"]
QUEUES: dict[bytes, str] = {k.encode("ascii"): v for k, v in SPEC["queues"].items()}
NOW = 1_800_000_000
KEY = b"local-contract-test"


def sign(body: bytes, timestamp: int, key: bytes = KEY) -> bytes:
    mac = hmac.new(key, b"%d." % timestamp, hashlib.sha256)
    mac.update(body)
    return mac.digest()


def submit(
    body: bytes, offset: int = 0, *, now: int = NOW, tag: bytes | None = None
) -> str | None:
    stamp = now + offset
    signature = sign(body, stamp) if tag is None else tag
    return router.route(body, timestamp=stamp, secret=KEY, signature=signature, now=now)


def test_window() -> None:
    past = submit(b"order.paid", -301)
    future = submit(b"order.paid", 301)
    print(f"\n-301s → {past} | +301s → {future}")
    assert (past, future) == (None, None)


def test_legacy() -> None:
    result = submit(b"invoice.paid")
    print(f"\ninvoice.paid → {result}")
    assert result == "billing"
    for age in (-300, 300):
        assert submit(b"invoice.paid", age) == "billing"
    for age in (-301, 301):
        assert submit(b"invoice.paid", age) is None


def test_no_settings() -> None:
    flags = {name for name, value in vars(module).items() if isinstance(value, bool)}
    tree = ast.parse(inspect.getsource(module))
    reads = {
        node.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
    }
    unused = ", ".join(sorted(flags - reads)) or "none"
    print(f"\nUnused boolean settings: {unused}")
    assert not flags, f"Unexpected settings: {sorted(flags)}"


def test_window_endpoints() -> None:
    for offset in (-300, 300):
        assert submit(b"order.paid", offset) == "billing"


def test_refund() -> None:
    assert submit(b"order.refunded") == "refunds"


def test_signed_timestamp() -> None:
    tag = sign(b"order.paid", NOW - 1)
    assert submit(b"order.paid", tag=tag) is None


def test_signed_body() -> None:
    tag = sign(b"order.paid", NOW)
    assert submit(b"order.refunded", tag=tag) is None


def test_wrong_key() -> None:
    tag = sign(b"order.paid", NOW, b"another-test-key")
    assert submit(b"order.paid", tag=tag) is None


def test_exact_bytes_only() -> None:
    for body in (b" order.paid", b"order.paid\n", b"\xff", b"order.paid\x00"):
        assert submit(body) is None


def test_interface() -> None:
    assert inspect.signature(router.route) == inspect.signature(router_base.route)


def test_inside_window_is_not_deduplication() -> None:
    tag = sign(b"order.paid", NOW)
    for _ in range(2):
        assert submit(b"order.paid", tag=tag) == "billing"


def test_matrix() -> None:
    """Recompute the expected delivery from the input dimensions alone."""
    events = [*QUEUES, b"unknown", b"order.PAID"]
    offsets = [-3600, -301, -300, -299, 0, 1, 299, 300, 301, 3600]
    total = mismatches = 0
    first: tuple[object, ...] | None = None
    for now, body, offset in product(range(NOW, NOW + 50), events, offsets):
        stamp = now + offset
        tags = {
            "original": sign(body, stamp),
            "other key": sign(body, stamp, b"other-test-key"),
            "other body": sign(body + b"!", stamp),
            "other timestamp": sign(body, stamp + 1),
        }
        for kind, tag in tags.items():
            fresh = now - LIMIT <= stamp <= now + LIMIT
            expected = QUEUES.get(body) if fresh and kind == "original" else None
            actual = submit(body, offset, now=now, tag=tag)
            total += 1
            if expected != actual:
                mismatches += 1
                if first is None:
                    first = (now, body, offset, kind, expected, actual)
    print(f"\nMatrix: {total:,} cases | {mismatches:,} mismatches")
    assert total == 10_000
    assert mismatches == 0, first
