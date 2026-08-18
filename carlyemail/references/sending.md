# Sending: attachments, scheduling, and what refuses you

## Attachments

Base64 in the send body:

```python
carly.messages.send(inbox, {
    "to": ["them@example.com"],
    "subject": "Invoice",
    "text": "Attached.",
    "attachments": [{
        "filename": "invoice.pdf",
        "content": base64.b64encode(pdf).decode(),
        "content_type": "application/pdf",
    }],
})
```

25MB total, or `attachment_too_large`. For an inline image set `content_id` and
reference it as `cid:` in the HTML body.

Reading one back gives a **signed URL, not bytes** — `get_attachment` returns a
link that expires, so fetch it rather than storing the URL.

## Scheduling

A draft with `send_at` is queued rather than sent:

```python
draft = carly.drafts.create(inbox, {"to": [...], "text": "...", "send_at": when})
carly.drafts.update(inbox, draft["draft_id"], {"send_at": None})   # call it back
```

`send_at` must be in the future. Setting it to null is the only way to stop a
queued send, and it only works while the status is still `scheduled` — once the
worker has claimed the draft, editing or deleting is refused with
`draft_in_flight`.

## What will refuse a send

| Code | Meaning |
| --- | --- |
| `organization_unverified` | Owner has not confirmed; only they can be emailed |
| `recipient_blocked` | On a send or reply block list |
| `recipient_not_allowed` | An allow list exists and this address is not on it |
| `daily_limit_reached` / `monthly_limit_reached` | Plan quota; carries `Retry-After` |
| `inbox_limit_reached` and the other caps | Plan limit; the fix names the tier, the price and the console address |
| `attachment_too_large` | Over 25MB |
| `send_at_in_past` | Scheduled for a time that has passed |
| `draft_in_flight` | The scheduler already claimed it |

A block written by a hard bounce or a spam complaint is **read-only**. It
cannot be deleted, deliberately: continuing to mail an address that complained
is what gets a whole sending domain throttled, and on a shared domain that is
everyone's problem, not only the sender's.

## Allow and block lists

Four lists per organization — allow and block, on receiving and on sending —
plus a `reply` direction that stops a thread continuing without cutting off the
address.

An **allow list is exhaustive as soon as it is not empty**. With no entries
everyone is permitted; add one and everyone else is refused. That is the point
of it, and the easiest way to lock an account out by accident.

Blocked inbound mail is kept, not deleted: stored with the `blocked` label, out
of default listings, raising `message.received.blocked`.

## Upgrading

There is no tool that upgrades a plan, and that is deliberate. A tool returning
a checkout link is a purchase path inside the agent, and a purchase belongs in
the account owner's own browser where they see the price before agreeing to it.

Every quota error carries the tier, the price and `https://console.carlyemail.com`.
Hand that to the account owner. Buying happens there, or through the REST
billing routes for a caller that already has a human in front of it.
