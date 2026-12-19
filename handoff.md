# Handoff from ticket 01

- Input for 02: router_window.py.
- Invariant: accept both billing names at ±300. Reject at ±301.
- Evidence to require: ticket 01 passes its window and legacy checks.
- Remaining change: route the refund event in cases.toml.
- Stop if earlier behavior regresses. Keep the verification log.
