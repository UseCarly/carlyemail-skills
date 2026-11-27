---
name: carlyemail
description: Build with the CarlyEmail Python or TypeScript SDK, CLI, REST API, or the carlyemail-toolkit packages for agent frameworks — inboxes, messages, threads, drafts, scheduled sends, attachments, allow/block lists, webhooks, the event log, and programmatic agent sign-up. Use when writing or reviewing code against CarlyEmail. Do not use for driving an already-connected MCP server (carlyemail-send-email) or for setting up an MCP connection (carlyemail-mcp).
---

# CarlyEmail SDK

CarlyEmail gives an agent a real email address. Same API from both languages;
the client is generated from the OpenAPI spec, so it cannot describe an
endpoint the server does not serve.

```bash
pip install carlyemail
npm install carlyemail
```

Keep the credential in `CARLYEMAIL_API_KEY`. Both clients read it by default.

## An account from nothing

Sign-up returns a working key in the response body — no dashboard, no OAuth
round trip. This is what lets an agent bootstrap its own mailbox mid-task.

```python
from carlyemail import CarlyEmail

carly = CarlyEmail()  # reads CARLYEMAIL_API_KEY
out = carly.agent.sign_up({
    "human_email": "maria@gmail.com",   # the owner: a person's own address
    "username": "support",
})
# out["api_key"], out["inbox_id"], out["organization_id"]
```

The key works immediately but is deliberately weak: the account can read its
own mail and **email only the owner address it signed up with** until the
owner's address is confirmed. That is the whole abuse gate, and it is why an
agent can prove its send/receive loop before a human is involved.

Sign-up sends no code. Request one when the account needs to email anyone
else; it goes to the owner's address. If you can read that inbox, read the
code yourself.

```python
carly.agent.request_verification_code()
carly.agent.verify({"otp_code": "123456"})   # now it can email anyone
```

`sign_up` refuses an owner address that already has an account (`409
account_exists`) — an email address is an identifier, not a credential. Returning
users go through `agent.sign_in` and then `agent.verify_sign_in`.

## Quick start

```python
inbox = carly.inboxes.create({"username": "hello"})

carly.messages.send(inbox["email"], {
    "to": ["you@example.com"],
    "subject": "Hello",
    "text": "Plain body",
})

# list() is an index — no bodies. Fetch the message to read one.
page = carly.messages.list(inbox["email"], limit=20)
full = carly.messages.get(inbox["email"], page["messages"][0]["message_id"])
body = full.get("extracted_text") or full.get("text")
```

```typescript
import { CarlyEmail } from "carlyemail";

const carly = new CarlyEmail();

const inbox = await carly.inboxes.create({ username: "hello" });
await carly.messages.send(inbox.email, { to: ["you@example.com"], text: "Hi" });

const page = await carly.messages.list(inbox.email, { limit: 20 });
const full = await carly.messages.get(inbox.email, page.messages[0].message_id);
```

Resources: `inboxes`, `messages`, `threads`, `drafts`, `lists`, `domains`,
`webhooks`, `events`, `metrics`, `apiKeys`, `pods`, `organizations`,
`inboxEvents`, `agent`, `auth`, `billing`.

Python is snake_case (`carly.api_keys`, `batch_get`); TypeScript is camelCase
(`carly.apiKeys`, `batchGet`). Methods take the inbox address as the first
positional argument and a body object second.

## Giving an agent framework the tools

Do not hand-write email tools for an agent framework. `carlyemail-toolkit`
ships the hosted MCP server's 25 tools — same names, descriptions and
schemas — as native function tools over the REST API, for the OpenAI Agents
SDK, LangChain (Python and JS), LiveKit Agents and the Vercel AI SDK.

```bash
pip install "carlyemail-toolkit[openai]"   # or [langchain], [livekit]
npm install carlyemail-toolkit             # carlyemail-toolkit/ai-sdk, /langchain
```

```python
from carlyemail_toolkit.openai import CarlyEmailToolkit

tools = CarlyEmailToolkit().get_tools(["list_messages", "get_thread", "reply_to_message"])
```

```typescript
import { CarlyEmailToolkit } from "carlyemail-toolkit/ai-sdk";

const tools = new CarlyEmailToolkit().getTools();
```

Name only the tools the agent needs; an unknown name raises rather than being
dropped. A key scoped to one inbox means no tool needs `inbox_id`. With several
inboxes, reads of threads and drafts go org-wide and everything else refuses
and names the inboxes — the same behaviour as the MCP server. Without a
framework, `from carlyemail_toolkit import CarlyEmailToolkit` returns each tool's
name, description, JSON Schema and a callable.

## Traps worth knowing

**`list` never returns a body.** It is a deliberate projection — sender,
subject, labels, a short `preview`. Call `messages.get` or `threads.get` for
text. Prefer `extracted_text` over `text`: it has the quoted reply chain
stripped.

**Reply, do not send.** `messages.reply(inbox, message_id, body)` stays on the
thread. `messages.send` starts a new conversation even if the subject matches.
`reply_all` is a separate method and off by default.

**A forward starts its own thread** on purpose, so it sets no `in_reply_to`.

**Messages are keyed by `(inbox_id, message_id)`.** One email addressed to two
of your inboxes is two messages sharing one RFC Message-ID. Looking one up by
id alone is the bug that loses the second copy.

**Quarantined mail is hidden by default.** Spam, blocked senders and mail that
failed authentication are stored and labeled, not dropped, and left out of
listings unless you ask: `include_spam`, `include_blocked`,
`include_unauthenticated`, `include_trash`.

**Pagination is keyset.** Pass `next_page_token` back unmodified. Do not
construct one.

**Idempotency.** Creates accept a `client_id`; replaying the same one returns
the original resource instead of making a second.

## References

Read these when the task reaches them; they are not needed to write an
ordinary send.

- [references/receiving.md](references/receiving.md) — polling, webhooks and
  signature verification, the delivery log, WebSockets, event types, and
  reading the event log back after an outage.
- [references/sending.md](references/sending.md) — attachments, scheduled
  sends, allow and block lists, and every code that refuses a send.

`https://docs.carlyemail.com/api-reference` is the source of truth for exact
signatures.
