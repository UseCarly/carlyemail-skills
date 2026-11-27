# CarlyEmail plugin and skills

[CarlyEmail](https://carlyemail.com) gives an AI agent a real email address: it
can send, receive, reply on the right thread, share the inbox with a team, and
be woken by a webhook when mail arrives.

This repository is the plugin: the hosted MCP server and the skills that teach
an agent to use it well, in one install. It follows the
[Agent Plugins](https://agent-plugins.org) layout (`plugin.json`, `mcp.json`,
`skills/`), with manifests for Claude Code, Cursor and Grok beside it.

## Install

**Claude Code**

```bash
claude plugin marketplace add UseCarly/carlyemail-skills
claude plugin install carlyemail@carlyemail-skills
```

Then run `/mcp`, choose **carlyemail**, and sign in.

**Cursor:** run `/add-plugin` in chat with this repository's URL, or add only
the server with the [Add to Cursor](https://carlyemail.com/cursor) button.

**Codex, Gemini CLI, OpenClaw, VS Code and others:** add the server
(`https://api.carlyemail.com/mcp`) using the steps at
[carlyemail.com/codex](https://carlyemail.com/codex) and the pages beside it,
and the skills with:

```bash
npx skills add UseCarly/carlyemail-skills
```

**Claude, ChatGPT, Grok and Perplexity:** add `https://api.carlyemail.com/mcp`
as a custom connector and sign in. Signing in the first time creates the
account.

## Skills

| Skill | Job |
| --- | --- |
| `carlyemail-mcp` | Connect a client to the hosted MCP server, and fix it when it will not connect |
| `carlyemail-send-email` | Draft, send, reply and forward through the MCP tools |
| `carlyemail-agent-inbox` | Set up an inbox an agent reads and acts on, safely: prompt injection, spoofing, allow lists, scoped keys |
| `carlyemail-team-inbox` | Share an inbox with people and other agents: assign, notes, members |
| `carlyemail` | Build against the CarlyEmail Python or TypeScript SDK |
| `carlyemail-cli` | Run CarlyEmail from a terminal, and script it |

`carlyemail-send-email` and `carlyemail-team-inbox` need a working MCP
connection; the others do not.

Detail that only some tasks need — full parameter lists, webhook setup,
attachments, refusal codes — lives in a `reference.md` or `references/`
beside the skill and is loaded on demand. `SKILL.md` is what is always in
context, so it carries the rules rather than the tables.

## The backend contract

`backend-contract.json` pins the exact tool list these skills describe, with a
hash of it and where it was read from. A skill that documents a tool the
server no longer serves is worse than no skill — it teaches a model to call
something that will fail — so the contract is checked rather than trusted:

```bash
python3 scripts/check_contract.py --from-manifest ../carlyemail/mcp-tools.json
```

`mcp-tools.json` is generated in the API repo from the live registry and
guarded by a test there, so this is a read rather than a parse. `--from-server
https://api.carlyemail.com/mcp` checks what is deployed right now instead, and
needs `CARLYEMAIL_API_KEY`. Add `--update` to re-pin after a deliberate change.

## Contributing

PRs against this repository. Skill content merged to `main` ships to installers
immediately, so treat `main` as published.
