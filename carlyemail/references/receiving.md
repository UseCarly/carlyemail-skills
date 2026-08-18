# Receiving mail

Three ways, in the order to reach for them.

## Polling

`messages.list` on a timer. No public URL, no infrastructure, works from a
laptop — the right default for a script or an example, and the reason a
template can run the moment somebody clones it.

```python
page = carly.messages.list(inbox, limit=20, labels=["unread"])
```

## Webhooks

```python
carly.webhooks.create({
    "url": "https://your-host/carlyemail",
    "event_types": ["message.received"],
})
```

Pushed the moment mail arrives. Verify the signature — both SDKs ship a helper:

```python
from carlyemail.inbound import verify_webhook
```

```typescript
import { verifyWebhook } from "carlyemail/webhooks";
```

Every attempt is recorded. `webhooks.list_attempts` returns the status code,
duration and failure body for the last 30 days, which is how you find out
whether your endpoint actually received something rather than asking the
customer to check their own server.

A failed delivery is retried, so one event can appear as several attempts.

## WebSocket

`wss://ws.carlyemail.com/v0` for low-latency streaming without a public URL —
useful behind NAT. There is no SDK wrapper yet; connect directly.

## Event types

```
message.received                     message.sent
message.received.spam                message.delivered
message.received.blocked             message.bounced
message.received.unauthenticated     message.complained
                                     message.rejected
domain.verified
```

Blocked and quarantined mail raises its own event rather than
`message.received`, so an endpoint subscribed to the ordinary one is never
woken by mail its owner asked to be rid of.

## Reading the log back

`events.list()` returns the events themselves, newest first, filterable by
inbox, type and window, defaulting to the last 7 days. That is how you recover
what a webhook endpoint missed while it was down.

`metrics` aggregates the same stream into counts over time — a graph, not a
catch-up.

Note that `/v0/inboxes/{id}/events` is a **different** stream: the
`label.added` / `label.removed` history for one inbox. It does not contain
message events.
