#!/usr/bin/env bash
# Run the frozen teaching case. Preserve verification.log as the filmed run.
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONUTF8=1 NO_COLOR=1
unset PYTEST_ADDOPTS PYTHONOPTIMIZE
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT

run() {
    printf '%s\n' "$*"
    "$@"
}

check_line() {
    grep -Fxq -- "$2" "$1" || {
        printf 'Missing expected evidence: %s\n' "$2" >&2
        exit 1
    }
}

run python --version
run pytest --version
run ruff --version
run mypy --version
run python token_budget.py

run export ROUTER=naive
run pytest test_ai_unit.py | tee "$work/demo"
grep -Eq '^8 passed in ' "$work/demo"

status=0
run pytest test_harness.py | tee "$work/noisy" || status=$?
if [[ "$status" != 1 ]]; then
    printf 'Expected pytest exit 1 for the negative control. Got %s.\n' "$status" >&2
    exit 1
fi
grep -Eq '^4 failed, 8 passed in ' "$work/noisy"
for test in test_window test_legacy test_no_settings test_matrix; do
    grep -Fq "FAILED test_harness.py::$test " "$work/noisy"
done
check_line "$work/noisy" '-301s → billing | +301s → billing'
check_line "$work/noisy" 'invoice.paid → None'
check_line "$work/noisy" 'Unused boolean settings: STRICT_MODE'
check_line "$work/noisy" 'Matrix: 10,000 cases | 700 mismatches'
echo "Negative control confirmed"

run ruff check .
run mypy --strict .
run export ROUTER=window
echo "pytest test_harness.py -k 'window or legacy'"
pytest test_harness.py -k 'window or legacy' | tee "$work/ticket"
grep -Eq '^4 passed, 8 deselected in ' "$work/ticket"
echo "Ticket 01 verified"

run export ROUTER=fixed
run pytest test_ai_unit.py | tee "$work/unit"
grep -Eq '^8 passed in ' "$work/unit"
run pytest test_harness.py | tee "$work/fixed"
grep -Eq '^12 passed in ' "$work/fixed"
check_line "$work/fixed" '-301s → None | +301s → None'
check_line "$work/fixed" 'invoice.paid → billing'
check_line "$work/fixed" 'Unused boolean settings: none'
check_line "$work/fixed" 'Matrix: 10,000 cases | 0 mismatches'
echo "Ticket 02 verified"
echo "Verification complete"
