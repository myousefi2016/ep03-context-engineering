"""Count declared file inputs and check all patches without an API or model."""

import difflib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NOISY = ("router_base.py", "noisy.md")
FOCUSED = (
    "router_base.py",
    "focused.md",
    "AGENTS.md",
    "cases.toml",
    "ticket_01.md",
    "handoff.md",
    "ticket_02.md",
)
BUDGET = 500


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def count(name: str) -> int:
    # One ASCII word/number run or one non-whitespace symbol per token.
    return len(re.findall(r"[A-Za-z0-9_]+|[^\s]", read(name)))


def changes(old: str, new: str, patch: str) -> int:
    before = read(old).splitlines(keepends=True)
    after = read(new).splitlines(keepends=True)
    rows = list(difflib.unified_diff(before, after, fromfile=old, tofile=new, n=3))
    if not rows or "".join(rows) != read(patch):
        raise SystemExit(f"Stale or empty patch: {patch}")
    added = sum(row.startswith("+") for row in rows[2:])
    removed = sum(row.startswith("-") for row in rows[2:])
    print(f"{patch}: +{added} -{removed}")
    return added + removed


def main() -> None:
    noisy = sum(map(count, NOISY))
    focused = sum(map(count, FOCUSED))
    print("Lexical tokens in declared input files")
    print(f"Shared base: {count('router_base.py')}")
    print(f"Noisy: {noisy} | Focused: {focused}")
    print(f"Focused budget: {BUDGET}")
    if not focused <= BUDGET < noisy:
        raise SystemExit("Expected only the focused packet to fit the budget")

    bad = changes("router_base.py", "router_naive_ai.py", "noisy.diff")
    good = changes("router_base.py", "router_fixed.py", "focused.diff")
    changes("router_naive_ai.py", "router_fixed.py", "minimal.diff")
    first = changes("router_base.py", "router_window.py", "window.diff")
    second = changes("router_window.py", "router_fixed.py", "refund.diff")
    print(f"From base: {bad} vs {good} changed lines")
    if not first + second == good < bad:
        raise SystemExit("Expected additive tickets and a smaller focused patch")
    print("All five patches match their sources")


if __name__ == "__main__":
    main()
