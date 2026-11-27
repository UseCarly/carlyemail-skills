# Sending: parameters, scheduling, refusals

Loaded when the details matter. The rules that apply to every send are in
`SKILL.md`.

## Parameters

Every sending tool takes `inbox_id`, which can be omitted when the key is
scoped to one inbox.

| Tool | Required | Also takes |
| --- | --- | --- |
| `send_message` | `to` | `cc`, `bcc`, `reply_to`, `subject`, `text`, `html`, `labels`, `headers`, `attachments` |
| `reply_to_message` | `message_id` | `to`, `cc`, `bcc`, `reply_to`, `text`, `html`, `reply_all`, `labels`, `headers`, `attachments` |
| `forward_message` | `message_id`, `to` | `cc`, `bcc`, `reply_to`, `subject`, `text`, `html`, `labels`, `headers`, `attachments` |
| `create_draft` | — | everything `send_message` takes, plus `in_reply_to`, `forward_of`, `reply_all`, `send_at`, `client_id` |
| `update_draft` | `draft_id` | `to`, `cc`, `bcc`, `reply_to`, `subject`, `text`, `html`, `send_at`, `add_labels`, `remove_labels`, `add_attachments`, `remove_attachments` |
| `send_draft` | `draft_id` | |
| `delete_draft` | `draft_id` | |

### Recipients on a reply

`reply_all` is **off** by default: a reply goes to the other side of the
conversation only.

Naming `to` takes the reply off its natural recipients entirely — that is how
you redirect an answer somewhere else. Otherwise the thread decides.

An explicit `cc` **replaces** the derived one rather than adding to it. That is
deliberate: replacing is the only rule that lets a caller *narrow* a reply-all,
and adding could only ever widen it. So passing `cc` with `reply_all` on drops
everyone who was copied on the original — pass all of them if you meant to keep
them.

### Forwarding

`text` is your note, placed above the quoted original; the quote is assembled
for you. `subject` overrides the automatic `Fwd:` prefix.

### Attachments

An array of `{filename, content, content_type, content_id, inline}`, where
`content` is base64. `filename` and `content` are required.

Base64 in a tool call spends context on the bytes, so prefer a link where a
link will do — but that is a cost to weigh, not a prohibition. For an inline
image, set `content_id` and reference it as `cid:` in the HTML body. 25MB total.

### Headers

Extra headers as a flat string map. `From`, `To`, `Cc`, `Bcc`, `Subject`,
`Date`, `Message-ID`, `In-Reply-To` and `References` are **ignored** — they are
set from the message itself, so a header cannot be used to change who a message
appears to be from or which thread it joins.

## Scheduling

`send_at` on a draft queues it instead of sending. ISO 8601, and it must be in
the future — `send_at_in_past` otherwise.

Setting `send_at` to null on `update_draft` calls a queued send back. That is
the only way to stop one.

Once the scheduler has claimed a draft it can no longer be edited or deleted:
`draft_in_flight`. That is the window between deciding to send and sending, and
a change inside it would reach the recipient as whichever version won.

## When a send is refused

Policy, not bugs. Report the reason rather than retrying.

| Code | Meaning | What to do |
| --- | --- | --- |
| `organization_unverified` | The owner has not confirmed the account, so it may email **only its own owner** | `request_verification_code`, then `verify_account` with the emailed code |
| `recipient_blocked` | The address is on a send or reply block list | Tell the user. Do not work around it |
| `recipient_not_allowed` | An allow list exists and this address is not on it | Adding to the allow list is the user's decision, not yours |
| `daily_limit_reached` / `monthly_limit_reached` | Plan quota | Carries `Retry-After`. The fix names the tier, the price and the console address — give that to the account owner |
| `attachment_too_large` | Over 25MB in total | Link to the file instead |
| `send_at_in_past` | Scheduled for a time that has passed | Omit `send_at` to send now |
| `draft_in_flight` | The scheduler already has it | Wait; it cannot be changed |
| `missing_recipient` / `missing_body` | Nothing to send | Fill it in from the request, or from the thread you are replying to, and call again |

A block that came from a hard bounce or a spam complaint is **read-only and
cannot be removed**. Continuing to mail an address that complained is what gets
a whole sending domain throttled, so never present it as something to override.
