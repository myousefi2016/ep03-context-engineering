# Release contract

## Function and trust boundary

`route(body, *, timestamp, signature, secret, now)` returns a queue name
or `None`. The caller supplies one raw event name as bytes, nonnegative
integer Unix seconds for the signed timestamp and trusted local clock,
the raw authentication tag as bytes, and a nonempty shared key as bytes.
All examples use disposable test keys and local clocks.

Authenticate the exact ASCII decimal timestamp, one period, and the
unmodified body bytes with HMAC-SHA256. Use the standard library digest
and `hmac.compare_digest`. An invalid tag returns `None`.
Reject signed timestamps strictly outside the inclusive interval
`[now - 300, now + 300]`. Accept both boundary seconds.

For authenticated, fresh requests, [cases.toml](cases.toml) defines the
only three recognized event names and their destinations. Unknown names,
including differences in case, whitespace or trailing bytes, return
`None`. Keep the existing function signature. Introduce no boolean
configuration switch. The guard checks module-level booleans and reports
names with no direct read in the module's syntax tree.

Freshness alone permits an exact repeat inside the window. The lab
intentionally shows that behavior. An actual delivery system also needs
a defined duplicate policy. HTTP parsing, encoding the tag for transport,
clock synchronization, key management and durable side effects are
outside this exercise.

## Independent checks

[test_ai_unit.py](test_ai_unit.py) exercises the modern demo with six
signed bodies and two missing tags. [test_harness.py](test_harness.py)
builds tags with the incremental HMAC interface. It computes the expected
queue from the input variant, interval and TOML file. It reads no
implementation table and does not call an implementation signing helper.

The matrix enumerates every combination below.

| Dimension | Inputs |
| --- | --- |
| 50 clocks | Consecutive integer seconds starting at 1,800,000,000 |
| 5 bodies | Three specified names, `unknown`, `order.PAID` |
| 10 offsets | −3600, −301, −300, −299, 0, 1, 299, 300, 301, 3600 seconds |
| 4 signatures | Original, another key, another body, another timestamp |

These dimensions give 10,000 deterministic cases. At each clock the
noisy demo routes two modern names at four invalid offsets and rejects
one legacy name at six valid offsets. That yields 50 × (2 × 4 + 6) = 700
mismatches. This grid weights each combination equally. Its error rate
does not estimate a live traffic rate.

## File budget and patch size

[token_budget.py](token_budget.py) counts each file in each declared
packet once. The local rule `[A-Za-z0-9_]+|[^\s]` counts a maximal ASCII
word or number run as one token and every other non-whitespace character
as one token. There is no provider tokenizer, tool transcript, duplicate
read, output, or message overhead in this metric.

| Input | Noisy | Focused |
| --- | ---: | ---: |
| router_base.py | 126 | 126 |
| noisy.md | 783 | — |
| focused.md | — | 33 |
| AGENTS.md | — | 64 |
| cases.toml | — | 46 |
| ticket_01.md | — | 67 |
| handoff.md | — | 69 |
| ticket_02.md | — | 46 |

The lab sets a 500-token review budget for the focused packet. This is a
local exercise limit. The tokenizer also checks five exact three-context-line
unified diffs produced with Python's `difflib`. A changed line counts as
one deletion and one insertion. File headers, hunk headers and unchanged
context do not count. Only router source changes enter the comparison.
