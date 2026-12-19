"""Use the same interface for each frozen implementation."""

import os
from types import ModuleType
from typing import Protocol

import router_fixed
import router_naive_ai
import router_window


class Router(Protocol):
    def route(
        self,
        body: bytes,
        *,
        timestamp: int,
        signature: bytes,
        secret: bytes,
        now: int,
    ) -> str | None: ...


def select(name: str) -> tuple[Router, ModuleType]:
    match name:
        case "naive":
            return router_naive_ai, router_naive_ai
        case "window":
            return router_window, router_window
        case "fixed":
            return router_fixed, router_fixed
        case _:
            raise ValueError(f"Unknown ROUTER: {name!r}")


router, module = select(os.environ.get("ROUTER", "fixed"))
