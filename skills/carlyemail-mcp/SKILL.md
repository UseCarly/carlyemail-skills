---
name: carlyemail-mcp
description: Connect a client to the hosted CarlyEmail MCP server, or diagnose a connection that is failing. Use for setup in Claude Code, Claude Desktop, Cursor, VS Code, Codex or any Streamable HTTP MCP client, for OAuth and API-key authentication, and for connection errors, empty tool lists, or 401 responses. Do not use when the connection already works and the task is to actually send or read mail — use carlyemail-send-email for that.
---

# CarlyEmail MCP

One hosted endpoint. There is nothing to install and no local process.

```text
https://api.carlyemail.com/mcp
```

## Connect

For any coding agent — Cursor, Windsurf, Codex, Claude Code — one command
writes the config wherever that tool keeps it. Prefer this to editing a config
file by hand; the file locations move and this does not.

```bash
npx add-mcp https://api.carlyemail.com/mcp
```

For claude.ai or ChatGPT, add `https://api.carlyemail.com/mcp` as a custom
connector. The client discovers the authorization server and walks the user
through a login; there is no key to paste. Signing in the first time creates
the account.

Step-by-step pages for each app: `https://carlyemail.com/claude`, `/claude-code`,
`/chatgpt`, `/codex`, `/cursor`, `/vscode`, `/gemini`, `/openclaw`, `/grok` and
`/perplexity`. Append `.md` to any of them for plain text.

Claude Code accepts a header, so an API key is enough there:

```bash
claude mcp add --transport http carlyemail https://api.carlyemail.com/mcp \
  --header "Authorization: Bearer $CARLYEMAIL_API_KEY"
```

Writing the config by hand, if a client needs it:

```json
{
  "mcpServers": {
    "carlyemail": {
      "type": "http",
      "url": "https://api.carlyemail.com/mcp"
    }
  }
}
```

Do not put an empty API key field in that config. A blank credential is still a
credential as far as the client is concerned, and it skips the browser sign-in
that would have worked.

## Authentication

Three forms, in order of preference.

- **OAuth** — browser sign-in. The endpoint is an OAuth 2.1 protected resource:
  an unauthenticated call answers `401` with a `WWW-Authenticate` header
  pointing at `/.well-known/oauth-protected-resource`, and the client follows
  that to the authorization server and completes a PKCE code flow. Both Client
  ID Metadata Documents and Dynamic Client Registration work. Use the bare URL
  with no credentials.
- **`Authorization: Bearer ce_...`** — an API key, for clients that take a
  header. Make one in the console under Keys, or with `POST /v0/api-keys`.
- **`?api_key=ce_...`** — accepted because some clients cannot set headers at
  all. Prefer a header: a query string ends up in logs, shell history and
  proxy records.

Access tokens are **audience-bound** — a token is accepted only if its `aud` is
exactly `https://api.carlyemail.com/mcp`. A token minted for another service by
the same authorization server is refused. If a client is failing auth while
holding what looks like a valid token, check that first.

An account with no key yet can create one from nothing: `POST /v0/agent/sign-up`
returns a working key in the response body. See the `carlyemail` skill.

## First run: the account has no inbox

This is the normal state after connecting, not an error. OAuth creates an
organization; it does not create a mailbox.

If `list_inboxes` comes back empty, create one with `create_inbox` and carry
on. Use the address the person asked for as `username` if they named one;
otherwise choose a sensible username yourself (`hello`, the project's name, the
job it is for). Don't stop to ask.

Every other tool needs an inbox, so a connection that looks broken on the first
real request is usually this.

## Diagnosing a failure

| Symptom | Cause | Fix |
| --- | --- | --- |
| 401 on every call | Empty or missing credential | Remove the empty `apiKey` field and let OAuth run, or set a real `Authorization: Bearer ce_...` |
| Connected, but tools do nothing useful | Organization owns no inbox | `create_inbox`, choosing the name yourself if none was given |
| `inbox_id_required` | Org has several inboxes and the tool needs one named | The error lists the candidates. Pick the one that fits the task and call again |
| `inbox_out_of_scope` | Key is scoped to one inbox, request named another | Use a key scoped to the org, or drop `inbox_id` |
| `organization_unverified` on send | Owner has not confirmed the account yet | `request_verification_code` mails a code to the owner's address. If you can read that inbox (a Gmail or Outlook connector, say), read the code yourself and pass it to `verify_account` |
| `inbox_limit_reached` and the other caps | Plan limit | The error names the tier, the price and the console address. Upgrading takes a card, so send the owner that link; there is no tool that upgrades |
| Tool list is empty | Client cached a failed handshake | Reconnect; if it persists the client is sending the handshake for a protocol version the server does not advertise |

## Protocol versions

The server serves two eras from one endpoint and negotiates automatically.
Clients on the older era send `initialize` and get a session. Clients on
`2026-07-28` and later are stateless and pass the version in
`params._meta["io.modelcontextprotocol/protocolVersion"]`.

That key is **camelCase**. A kebab-case spelling is silently treated as a
legacy request, which connects and then behaves subtly differently — worth
checking first if a modern client is getting old-era behaviour.

`server/discover` lists the versions the server advertises. Nothing here needs
configuring; it matters only when diagnosing a client that negotiates oddly.

## Searching

`search_messages`, `search_threads` and `search` take Gmail's syntax, so
narrow in the query rather than paging through everything:

```text
invoice from:sam@gmail.com has:attachment newer_than:30d -label:done
```

`"exact phrase"`, `-word`, `from:`, `to:`, `subject:`, `label:` / `-label:`,
`is:unread` / `is:read`, `has:attachment` (messages only), `after:YYYY-MM-DD`,
`before:YYYY-MM-DD`, `newer_than:7d` / `older_than:1m`. Every plain word must
appear somewhere; results are newest first.

## Reading more than one page

Every list and search tool returns `next_page_token` when more remains. Pass it
back as `page_token` for the next page. Without it a caller sees only the most
recent `limit` items and cannot reach older mail at all — so a task like
"summarise last month" needs either paging or a `before`/`after` window, not a
bigger `limit`.

`limit` is capped at 200 regardless of what is asked for.

## Inbox settings worth knowing

`update_inbox` does more than rename:

- `forwarding: true` gives the inbox a `forwarding_address`. Mail forwarded
  there lands in the inbox. Use it when the inbox's own address receives
  somewhere else, such as a custom domain whose mail is on Gmail or Microsoft
  365: set that mailbox to forward to the address, then read the provider's
  confirmation email in the inbox and finish the step yourself.
- `agent: {instructions, actions, tone}` switches on the built-in agent, which
  acts on each new email without you. Actions:
  `draft_reply, send_reply, forward, add_labels, assign, mark_spam, archive, trash`.
  It uses only the
  labels, teammates and forwarding addresses written in `instructions`.
  `actions: []` turns it off. `get_inbox` shows the settings.

## Teams

An organization can have several people, each an owner, admin or member, and
a member can be limited to some inboxes. `list_members` shows who is there;
`invite_member` adds someone (they are emailed and join when they sign in);
`update_member` and `remove_member` change or end their access. Removing a
person revokes every key they held. The `carlyemail-team-inbox` skill covers
working a shared inbox.

## Scoping

`auth_me` reports which organization and inbox the current credential can
reach. When a key is scoped to a single inbox, **omit `inbox_id`** on every
tool that takes one and it is inferred. Passing a different inbox's id with a
scoped key is refused rather than quietly narrowed.
