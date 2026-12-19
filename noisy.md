# Refund routing • channel export

Please finish the refund webhook change in router_base.py. Make sure paid
orders still work. QA is waiting for the branch. Several teams commented
below. Some notes predate the last design meeting.

## Product kickoff

We have a single endpoint for the shop. Partners deliver one event name per
message, a timestamp, and an authentication tag. The billing service already
accepts order.paid. Refunds are still going to a daily manual export.
We need order.refunded to go to the refunds queue. The sender cannot
change the format this quarter. Shipping also asked about parcel.delayed
but its consumer has no release date.

## Architecture notes from last sprint

We should use a routing table so we can add more names without growing an
if chain. Someone suggested an alias registry. Someone else suggested we
translate all the aliases in the partner gateway first. Keep the router
small. There is no time to migrate configuration to a new package.
For now put new switches in the module. We might add a strict mode so the
on-call team can turn on more checks for new accounts. No one has settled
on an environment variable or a rollout plan.

## Log excerpt from a development session

    09:02:01 delivery order.paid accepted by billing
    09:03:10 worker billing before=7 after=8
    09:03:15 worker billing checkpoint updated
    09:04:18 queue refunds consumer attached
    09:04:23 delivery order.refunded no matching route
    09:04:25 dashboard retries pending
    09:05:00 dashboard refresh complete

The event body is just the name. The UI uses a JSON envelope to display it.
Do not parse JSON in the router. The log field for arrival time is recorded
by the dashboard and is sometimes delayed after reconnects. Every timestamp
in the examples above uses the demo clock.

## Notes imported from the partner migration

The original billing partner still sends invoice.paid. Existing support
agreements require the same billing destination. The partner dashboard has
already switched to the order label. The old endpoint was meant to be
retired last summer. New demo accounts should show only order.paid. The
release owner requires a signed timestamp within 300 seconds of now, with
both endpoints accepted. Unknown names should return None.

## Follow-up from the SDK prototype

Treat the gateway as the owner of freshness. Rely on signature validation
here and keep delayed deliveries so the import job can be restarted from
yesterday's data. We want the endpoint to be forgiving while we demonstrate
a backlog replay. The replay tool sends the original delivery, including
its historical timestamp. The product manager asked if we could call this
option strict mode in the docs.

## Test plan copied from the demo

Run a valid paid order, a valid refund, an unknown event, and a mismatched
signature. The smoke tests use contemporary timestamps and only modern
event names. We have no partner sandbox for the old integration. Keep
the demonstrations local. Do not use a real signing credential.

## Unresolved review thread

- Rename the queue refunds to returns when the warehouse team migrates.
- Marketing already approved the name refunds for this release.
- Prefer a dictionary with the two current names and remove old aliases.
- Keep the original function signature to avoid changing our caller.
- Expose a strict mode flag for later. Do not gate this launch on it.
- Should the gateway check event age? The infrastructure proposal says yes.
- Support needs the replay tool to work during the demo.

## Delivery request

Please produce the router for today's demo. Use the two modern event names,
keep signature verification, and leave space for the strict mode rollout.
Attach your local test results. We can revisit partner compatibility and
the gateway's delivery policy during the next review.

## Later demo clarification

Reserve a setting for the future rollout. Do not wire that setting into
routing yet. The demo relies on the gateway for checking event age.
