# Two briefs, one webhook router

**The Fast Path · AI Software Engineering · Episode 03**

A signed payment arrived 301 seconds late. The demo router sent it to billing.
All eight demo tests passed. Run the two saved implementations against the
same contract to see which rule the demo missed.

## Reproduce the episode

Use Python 3.12 and Bash on Linux, macOS or WSL. The lab has no external
services, model calls, or API keys. Only the initial tool installation needs
a package source. The captured run used Python 3.12.16.

```bash
git clone https://github.com/myousefi2016/ep03-context-engineering.git
cd ep03-context-engineering
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
./verify.sh
```

**Expect four failures in the first harness run.** The script checks their
names, counts and measured results. Missing or extra failures stop the run.
It then checks both tickets and the repaired router. Success ends with
`Verification complete` and exit code zero.

[verification.log](verification.log) is a real, preserved transcript. To
capture a fresh comparison without changing it, run
`set -o pipefail` followed by `./verify.sh | tee rerun.log`. Versions and
timings can differ. To check only the final router, run the following.

```bash
export ROUTER=fixed
ruff check .
mypy --strict .
pytest test_ai_unit.py
pytest test_harness.py
```

## Results

| Measurement | Noisy demo | Focused change |
| --- | ---: | ---: |
| Lexical tokens in declared input files | 909 | 451 |
| Lines added and removed from the same base | +7 / −3 | +4 / −0 |
| Demo tests passed | 8/8 | 8/8 |
| Contract tests passed | 8/12 | 12/12 |
| Incorrect decisions out of 10,000 | 700 | 0 |

The first three failing tests expose distinct problems. A valid signature
can outlive the delivery window, an older partner loses its billing route,
and the demo ships a setting that nothing reads. The fourth test measures
the routing consequences over a grid. It catches the first two problems
again. The unused switch produces no routing decisions of its own.

## Follow the changes

1. Start with [router_base.py](router_base.py). Both paid names already work.
   The requested change adds freshness and refunds.
2. Read the migration note and the final demo request in [noisy.md](noisy.md).
   Compare [the demo](router_naive_ai.py) with [the base](noisy.diff).
3. Read [the focused request](focused.md), [AGENTS.md](AGENTS.md) and
   [the executable cases](cases.toml). [Ticket 01](ticket_01.md) adds the
   [time check](window.diff). The [handoff](handoff.md) preserves its boundary
   tests. [Ticket 02](ticket_02.md) adds [refunds](refund.diff).
4. Compare [the focused patch](focused.diff) against the same base.
   [minimal.diff](minimal.diff) shows the separate change from the noisy
   implementation to [the working router](router_fixed.py). Its 14 changed
   lines are excluded from the 10-versus-4 comparison.

Run `python token_budget.py` to recount both input packets and regenerate
each unified diff in memory for comparison with the checked-in patch.
See [spec.md](spec.md) for the counting rule and matrix dimensions.

## What this comparison measures

Two separate AI coding sessions produced the example implementations from
the same starting source. One followed a deliberately contradictory demo
brief. Its first draft used a flag to gate freshness. A follow-up explicitly
asked to leave the setting unwired and rely on the gateway. That clarification
is included in the saved brief. The other session received both focused
tickets and the handoff together and produced two files. The integration
harness checked both stages afterward. Ruff removed an extra blank line in
the demo before measurement.

This is a constructed conflict between demo and release requirements.
Authority, wording, organization, and length all differ. The rerun tests
the saved code and input files. It cannot establish that longer prompts
cause worse code, predict another model's behavior, or measure provider
billing. The transferable experiment is to write down a rule, turn it
into a failing check, then keep that check across the next edit.
