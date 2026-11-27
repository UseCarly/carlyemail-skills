---
name: carlyemail-cli
description: Run CarlyEmail from a terminal — create an account and inbox, send, read, search, reply, manage drafts, webhooks, custom domains and billing, and load credentials into a shell. Use when working in a shell or writing scripts, when the user wants an email address without writing code, or when troubleshooting the carlyemail command. Do not use for writing application code against the SDK (carlyemail), for driving an already-connected MCP server (carlyemail-send-email), or for MCP setup (carlyemail-mcp).
---

# CarlyEmail CLI

```bash
npx carlyemail signup
```

Same npm package as the TypeScript SDK, so `npm i -g carlyemail` also installs
the `carlyemail` command.

## A working mailbox in two commands

```bash
carlyemail signup                    # asks for your email and a name, prints the address
carlyemail verify 123456             # the code emailed to you
```

Sign-up returns a key. Load it — and the inbox address — into the shell instead
of copying it around:

```bash
eval "$(carlyemail env)"
```

That sets `CARLYEMAIL_API_KEY` and `CARLYEMAIL_INBOX` for this shell, which is
also what the SDKs read. It is the fastest path from nothing to a working agent
mailbox, and the one people miss.

## Commands

| | |
| --- | --- |
| **Account** | `signup`, `signin`, `verify`, `whoami`, `env` |
| **Inboxes** | `inboxes`, `create`, `name`, `delete` |
| **Reading** | `messages`, `read`, `search`, `threads` |
| **Writing** | `send`, `reply`, `drafts`, `draft`, `send-draft` |
| **Plumbing** | `webhook`, `webhooks`, `domain`, `domains`, `mcp` |
| **Billing** | `plan`, `upgrade`, `billing` |

`carlyemail --help` lists them all; each command takes `--help` too.

## Sending

```bash
carlyemail send \
  --from my-agent@agents.carlyemail.com \
  --to someone@example.com \
  --subject "Hi" \
  --text "Hello from an agent"
```

Reply on the thread rather than starting a new one:

```bash
carlyemail reply my-agent@agents.carlyemail.com --last --text "On it."
```

`--last` picks the most recent message the inbox did not send itself — it skips
your own sent mail, so a script woken by an arrival replies to the arrival. To
answer a specific message, pass its id instead. Reply-all is `--all`, opt in:
quietly copying everyone on the original is how an agent mails people the
caller never saw.

Write without sending, then send after review:

```bash
carlyemail draft my-agent@agents.carlyemail.com \
  --to someone@example.com --subject "Proposal" --text "..."
carlyemail send-draft my-agent@agents.carlyemail.com dft_123
```

Almost every command takes the inbox as its **first positional argument** —
`draft`, `send-draft`, `read`, `messages`, `search`, `threads`, `drafts`,
`reply`. `send` is the exception: it takes `--from` instead.

## Before it will send anywhere

A new account can email **only the owner address it signed up with** until
`carlyemail verify <code>` runs. That is deliberate — it means an agent can
prove its send/receive loop end to end before any human is involved, without
handing free outbound mail to whoever typed in a stranger's address.

If a send is refused, the reason comes back as a code: `organization_unverified`
(run `verify`), `recipient_blocked` or `recipient_not_allowed` (the account's
lists), `daily_limit_reached` or `monthly_limit_reached` (`carlyemail upgrade`
prints a checkout link for the owner).

## Scripting it

```bash
eval "$(carlyemail env)"
carlyemail messages "$CARLYEMAIL_INBOX" --json | jq -r '.messages[].subject'
```

Commands take `--json` for machine-readable output. Without it they print for a
person, and that format is not a stable interface — parse the JSON.

Reading is a two-step, same as the API: `messages` is an index with no bodies,
`read <inbox> <message-id>` gets the text.

`carlyemail mcp` prints the MCP endpoint, for pasting into a client config —
see the `carlyemail-mcp` skill for what to do with it.

## Troubleshooting

| Symptom | Cause |
| --- | --- |
| `command not found` | Use `npx carlyemail`, or `npm i -g carlyemail` |
| Every command says unauthorized | No key in the environment — run `eval "$(carlyemail env)"`, or `carlyemail signin` |
| Commands work but the inbox is empty | The account has no mailbox yet; `carlyemail create` |
| Sends refused, reads fine | Account not verified — `carlyemail verify <code>` |
