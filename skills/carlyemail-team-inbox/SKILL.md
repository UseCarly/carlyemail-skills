---
name: carlyemail-team-inbox
description: Work a CarlyEmail inbox that people and agents share — hand a thread to a teammate or another agent, leave notes, see who sent what, and add or remove people. Use when a task mentions a team, a colleague, assigning, handing off, escalating, notes on a conversation, or who can see an inbox. Do not use for plain sending (carlyemail-send-email) or connection setup (carlyemail-mcp).
license: MIT
metadata:
  author: CarlyEmail
  homepage: https://carlyemail.com
  source: https://github.com/UseCarly/carlyemail-skills
  documentation: https://docs.carlyemail.com/concepts/team
---

# Team inbox

People and agents can work the same inbox. Each thread can have one
assignee, carry notes the team can see, and every sent message records who sent
it.

## Who is on the team

`list_members` returns each person's `member_id`, role (`owner`, `admin`,
`member`) and the inboxes they can see. A member limited to some inboxes sees
nothing else, and neither does a key they make.

- `invite_member` with `email`, `role` and optionally `inbox_ids`. They are
  emailed and join when they sign in with that address. Invite them yourself
  when the person asks to add someone.
- `update_member` changes `role`, `inbox_ids` or `name`. Role and inbox access
  **replace** the current values, so pass the full list you want.
- `remove_member` ends their access and revokes every key they held.

An address on a CarlyEmail domain can't be a member; members are people with
their own email.

## Handing a thread over

`update_thread` with `assignee_id` hands the thread to someone: a `member_id`
for a person, an API key's id for another agent, or `"me"`. Pass `""` to
unassign. One assignee per thread.

`list_threads` takes `assignee`:

- `assignee=me` — threads assigned to the caller
- `assignee=none` — threads nobody has taken
- `assignee=<member_id>` — a teammate's threads

A good loop for an agent working alongside people: take `assignee=none`,
handle what you can, and assign the rest to whoever the person said owns that
kind of mail (refunds to Maria, invoices to finance).

## Being told instead of polling

A webhook can wake an agent the moment a teammate hands it a thread. Create
one with `"event_types": ["thread.assigned"]` (`POST /v0/webhooks`); each
delivery carries the thread, the new assignee and who assigned it. Also
available: `thread.unassigned`, `thread.labels.updated`, `draft.created`,
`draft.updated`, `draft.sent`, `draft.deleted`. A webhook made without
`event_types` gets only message and domain events, so name these to get them.

## Notes

`add_note` with `thread_id` and `text` leaves a note on the conversation. It
is never sent outside the organization. Use it when you hand a thread over:
say what you found, what you tried, and what is left, so whoever opens it next
doesn't start from zero. `get_thread` returns the notes and any drafts in
progress.

## Who sent what

Sent messages carry `sent_by`: the member or the API key that sent them.
Drafts carry `created_by` and `updated_by`, and label changes record who made
them. Before you reply on a thread a teammate is working, read the thread and
its notes so you don't answer twice.

## Errors

| Code | Meaning | Fix |
| --- | --- | --- |
| `member_limit_reached` | The plan's people cap (free 3, startup 10, business 50) | Upgrading takes a card; send the owner the console link from the error |
| `inbox_out_of_scope` | The caller can't see that inbox | Use an inbox in scope, or an owner or admin key |
| `inbox_id_required` | Several inboxes in scope | Pick the one that fits from the candidates the error lists |
