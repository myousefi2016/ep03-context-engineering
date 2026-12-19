# 01 • Bound the signed timestamp

Copy router_base.py to router_window.py. Reject a timestamp more than
300 seconds ahead of or behind now. Accept both endpoints. Change no
routes. Verify signed offsets of ±300 and ±301 for both billing names.

Run: ROUTER=window pytest test_harness.py -k 'window or legacy'
