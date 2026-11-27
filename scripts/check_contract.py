#!/usr/bin/env python3
"""Check these skills against the tool list the server actually serves.

A skill that names a tool the server no longer has is worse than no skill: it
teaches a model to call something that will fail, at the moment somebody is
trying the product for the first time. So the tool list is pinned here with a
hash rather than trusted to stay accurate.

    python scripts/check_contract.py --from-manifest ../carlyemail/mcp-tools.json
    CARLYEMAIL_API_KEY=ce_... python scripts/check_contract.py \
        --from-server https://api.carlyemail.com/mcp

The manifest is the truth for "what is about to be deployed"; the server is the
truth for "what is deployed right now". Both are *read*, never parsed —
`mcp-tools.json` is generated in the API repo from the live registry by
`tools/gen_mcp_manifest.py` and guarded by a test there.

That is a correction, not a preference. This script used to recover the names
by regex over `app/mcp/tools.py`, and got it wrong twice in one afternoon:
first missing `search` and `fetch`, which are registered in `app/mcp/chatgpt.py`
and merged in by `all_tools()`, so it pinned 27 while a client saw 29; then, on
the fix, matching schema property names too and enrolling `query`, `inbox_id`
and `id` as tools. A list of names is not something to infer from the shape of
somebody else's source code.

    python scripts/check_contract.py --update --from-manifest <path>

re-pins after a deliberate change. Re-pinning is a decision — a skill that
mentions a removed tool has to be edited in the same commit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTRACT = ROOT / "backend-contract.json"

def digest(tools: list[str]) -> str:
    return hashlib.sha256("\n".join(sorted(tools)).encode()).hexdigest()


#: Every identifier the API is known to use: tool parameters, the error codes it
#: raises, and the field names in its published schemas. Filled in from the
#: manifest, which is generated from the source in the API repo.
#:
#: There used to be a hand-kept allowlist here instead, and it was theatre: it
#: grew by one entry every time the check complained, so it could not fail. A
#: list of things-that-are-fine, maintained by whoever is trying to get green,
#: accepts everything eventually.
KNOWN_NAMES: set[str] = set()


def from_manifest(path: Path) -> list[str]:
    """Read `mcp-tools.json`, which the API repo generates from its registry."""
    published = json.loads(path.read_text())
    tools = published["tools"]
    KNOWN_NAMES.update(p for tool in tools for p in tool.get("parameters", []))
    KNOWN_NAMES.update(published.get("errorCodes", ()))
    KNOWN_NAMES.update(published.get("schemaFields", ()))
    return sorted(tool["name"] for tool in tools)


def from_server(url: str) -> list[str]:
    """Ask the deployed server. `tools/list` is authenticated — a real client
    reaches this point having completed OAuth; this script uses a key."""
    key = os.environ.get("CARLYEMAIL_API_KEY")
    if not key:
        raise SystemExit(
            "--from-server needs CARLYEMAIL_API_KEY (tools/list is authenticated).\n"
            "Use --from-manifest to check without one."
        )
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}).encode()
    request = urllib.request.Request(url, data=body, method="POST")
    request.add_header("content-type", "application/json")
    request.add_header("accept", "application/json, text/event-stream")
    request.add_header("authorization", f"Bearer {key}")
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read())
    return sorted(tool["name"] for tool in payload["result"]["tools"])


def documents() -> list[pathlib.Path]:
    """Every file a skill can load: the SKILL.md and anything it references.

    References were unchecked at first, which is the wrong way round — they are
    where the detailed tool names live, so they are where a wrong one hides.
    """
    found = set(ROOT.glob("skills/*/*.md")) | set(ROOT.glob("skills/*/references/*.md"))
    return sorted(found)


def skills_mentioning(tool: str) -> list[str]:
    """Which files name this tool — so a removal says what to edit."""
    return [
        str(doc.relative_to(ROOT))
        for doc in documents()
        if re.search(rf"\b{re.escape(tool)}\b", doc.read_text())
    ]


def invented(tools: list[str]) -> list[tuple[str, str]]:
    """Tool names the skills use that the server does not serve.

    The opposite failure from a removed tool, and the likelier one while skills
    are written by hand: a plausible name recalled rather than checked. Matches
    only backticked snake_case, so prose about sending is not a hit.

    Every name is checked against the API's own published vocabulary — tools,
    their parameters, its error codes, its schema fields — so there is nothing
    to hand-maintain and nothing to quietly widen.
    """
    known = set(tools)
    out = []
    for doc in documents():
        for name in sorted(set(re.findall(r"`([a-z][a-z0-9_]{3,})`", doc.read_text()))):
            if "_" in name and name not in known and name not in KNOWN_NAMES:
                out.append((str(doc.relative_to(ROOT)), name))
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--from-manifest", metavar="PATH")
    parser.add_argument("--from-server", metavar="URL")
    parser.add_argument("--update", action="store_true")
    args = parser.parse_args()

    if args.from_manifest:
        tools = from_manifest(Path(args.from_manifest).expanduser())
        source = "mcp-tools.json"
    elif args.from_server:
        tools, source = from_server(args.from_server), args.from_server
    else:
        parser.error("pass --from-manifest or --from-server")

    if args.update:
        CONTRACT.write_text(
            json.dumps({"source": source, "toolsSha256": digest(tools), "tools": tools}, indent=2)
            + "\n"
        )
        print(f"pinned {len(tools)} tools from {source}")
        return 0

    if not CONTRACT.exists():
        print("no backend-contract.json — run with --update to create it")
        return 1

    pinned = json.loads(CONTRACT.read_text())
    ghosts = invented(tools)
    matches = digest(tools) == pinned["toolsSha256"]

    if matches and not ghosts:
        print(f"contract matches: {len(tools)} tools, no invented names")
        return 0

    if not matches:
        print(f"contract does NOT match {source}")
        for tool in sorted(set(tools) - set(pinned["tools"])):
            print(f"  + {tool}  (new — consider documenting it)")
        for tool in sorted(set(pinned["tools"]) - set(tools)):
            where = skills_mentioning(tool)
            note = f"still named in: {', '.join(where)}" if where else "not named in any skill"
            print(f"  - {tool}  ({note})")
    for where, name in ghosts:
        print(f"  ! {where} names `{name}`, which the server does not serve")
    if not matches:
        print("\nEdit the skills, then re-run with --update.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
