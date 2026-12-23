---
title: "Obey Python SDK"
description: "Install the Obey Python SDK, run a prompt, keep a durable job across restarts, answer tool approvals, stream answers, and handle errors."
weight: 8
---

# Obey Python SDK

Run prompts, keep durable sessions, and follow agent work from Python, with a
synchronous and an async client. Read the [SDK overview]({{< ref "/obey/sdks" >}})
first for the shared concepts.

## Install

```sh
pip install obey-sdk
```

or, in a uv project:

```sh
uv add obey-sdk
```

The package is imported as `obey`. An unrelated PyPI package named `obey` uses
the same import name, so do not install both in one environment.

## Requirements

- Python 3.11 or later. The SDK has no runtime dependencies.
- The `obey` CLI on your `PATH`, installed with `festival install obey`.
- A running Obey daemon with a camp, a provider, and a model configured. The
  SDK never starts, stops, or configures the daemon.
- Obey 0.12.0 or later for sessions, approvals, and observation, and 0.13.0
  or later for session timers.
- Obey 0.15.0 or later for pools, paired machines, usage totals, and
  `min_context`.

## Quick start

Replace the camp, provider, and model with ones your daemon has configured.

```python
from obey import Client

with Client.from_path(camp="my-camp") as client:
    result = client.run_prompt(
        "Summarize the current project",
        provider="your-provider",
        model="your-model",
        timeout=120,
    )
    print(result.text)
```

`run_prompt` creates its own session and stops it when the answer arrives.
`AsyncClient` has the same methods as `Client`.

## What you can do

| Task | Method |
| --- | --- |
| Run one prompt | `run_prompt`, `stream_prompt` |
| Start or reopen a durable session | `create_session`, `open_session` |
| Send work and wait for the result | `session.send`, `turn.wait`, `turn.state` |
| Recover a turn after a restart | `open_turn`, or `session.send` again with the same `idempotency_key` |
| Answer tool approvals | `session.pending_approvals`, `session.respond_approval` |
| Watch activity | `session.attach`, `client.observe` |
| Read history | `session.transcript` |
| Manage timers the model set | `session.timers`, `session.cancel_timer`, `timer_fired` events |
| Stop work | `turn.cancel`, `session.stop` |
| List providers and models | `providers`, `models`, `refresh_models`, `preflight` |
| Read pool health and free slots | `pools` |
| List paired machines and what they last reported | `machines`, `machine_status` |
| Add up tokens and cost | `usage_rollup` |
| Check whether a provider keeps what it is sent on this machine | `ProviderInfo.on_device` |
| Check the installed Obey | `capabilities`, `refresh_capabilities`, `status` |

Closing a client ends its `obey` child processes. It never stops a session;
only `session.stop()` does.

## Run a durable job

This job survives a restart. It saves the prompt and an idempotency key to
`job.json` before sending, and saves the session as soon as it exists. Stop the
script at any point and run it again: the daemon returns the turn it already
accepted instead of running the prompt twice.

```python
"""Run a job through a durable session and pick it up again after a restart.

The job file holds the prompt, an idempotency key and, once created, the
session. Run this script, stop it at any point, and run it again: the daemon
returns the original turn instead of running the prompt twice.
"""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

from obey import Client, SessionRef

CAMP = "my-camp"
PROVIDER = "your-provider"
MODEL = "your-model"


def main(path: str = "job.json") -> None:
    store = Path(path)
    if store.exists():
        job = json.loads(store.read_text())
    else:
        job = {"prompt": "Draft release notes for the last ten commits", "key": uuid.uuid4().hex}
        store.write_text(json.dumps(job))  # save the key before sending

    with Client.from_path(camp=CAMP) as client:
        if "session" in job:
            session = client.open_session(SessionRef(*job["session"]))
        else:
            session = client.create_session(provider=PROVIDER, model=MODEL)
            job["session"] = [session.ref.camp_id, session.ref.session_id]
            store.write_text(json.dumps(job))

        turn = session.send(job["prompt"], idempotency_key=job["key"])
        print(turn.wait().text)


if __name__ == "__main__":
    main(*sys.argv[1:])
```

Session creation is never retried for you, so save the session reference as
soon as you have it.

## Answer tool approvals

In `supervised` mode, each gated tool call waits for your decision. Create the
session with `mode="supervised"`. This script opens an existing session by its
camp and session IDs, approves calls to two tools, and denies the rest.

```python
"""Answer the pending tool calls of a supervised session.

Calls to the tools in ALLOWED are approved and every other call is denied.
Usage: python approvals.py CAMP_ID SESSION_ID
"""

from __future__ import annotations

import sys

from obey import ApprovalDecision, Client, SessionRef

ALLOWED = {"read_file", "list_files"}


def main(camp_id: str, session_id: str) -> None:
    with Client.from_path() as client:
        session = client.open_session(SessionRef(camp_id, session_id))
        for approval in session.pending_approvals():
            allowed = approval.tool_name in ALLOWED
            reason = "" if allowed else f"{approval.tool_name} is not allowed here"
            session.respond_approval(
                ApprovalDecision(call_id=approval.call_id, approve=allowed, reason=reason)
            )
            print(approval.tool_name, "approved" if allowed else "denied")


if __name__ == "__main__":
    main(*sys.argv[1:3])
```

A real program might ask a person instead of using a fixed list.

## Stream a response

`stream_prompt` returns events as they arrive. This uses the async client.

```python
import asyncio

from obey import AsyncClient, EventKind


async def main() -> None:
    async with AsyncClient.from_path(camp="my-camp") as client:
        stream = await client.stream_prompt(
            "Explain this repository", provider="your-provider", model="your-model"
        )
        async with stream:
            async for event in stream:
                if event.kind is EventKind.MESSAGE_DELTA and event.delta is not None:
                    print(event.delta.text, end="", flush=True)
            result = await stream.result()
        print(f"\n{result.usage.output_tokens} output tokens")


asyncio.run(main())
```

Some providers return only the final answer. Then the stream has no
`message_delta` events and `stream.fidelity` is `final_only`.

## Run on a model pool

A [model pool]({{< ref "/obey/model-pools" >}}) spreads work over the machines in it.
To run on one, pass the pool's name as both the provider and the model.

```python
from obey import Client, UsageRollupRequest

POOL = "team-pool"

with Client.from_path(camp="my-camp") as client:
    for pool in client.pools(POOL).pools:
        for member in pool.members:
            print(f"{member.id}: {member.health}, {member.available_slots} slots free")

    result = client.run_prompt(
        "Summarize the current project", provider=POOL, model=POOL, min_context=16384
    )
    print(result.text)
    print("served by", result.pool_member, "on", result.node)

    usage = client.usage_rollup(UsageRollupRequest(since="24h", by=("machine",)))
    for row in usage.rows:
        print(row.machine, row.tokens_input, row.tokens_output)
```

`min_context` is the smallest context window, in tokens, the session needs. A pool
session is placed only on members that have it. If none do, the call fails
before a session is created.

`Result.pool_member` and `Result.node` name the pool member and machine
that served the turn. `turn.wait` sets them for every turn that ran on a pool.
For `run_prompt` and `stream_prompt` without a camp, this needs SDK 0.4.1 and
Obey 0.15.2 or later. They are empty for hosted providers.

Usage can be grouped by model, provider, machine, pool member, or agent. If a
paired machine could not be read, it is listed in `usage.unavailable`.

## Handle errors

Every failure raises `ObeyError`. Its `code` is a stable string, and it carries
what you need to recover: the session, the turn, the idempotency key and, for a
one-shot prompt, the partial result.

```python
from obey import Client, ObeyError

with Client.from_path(camp="my-camp") as client:
    try:
        result = client.run_prompt(
            "Summarize the current project", provider="your-provider", model="your-model"
        )
        print(result.text)
    except ObeyError as error:
        print(error.code, error.message)
        if error.partial is not None:
            print("session:", error.partial.session.session_id)
```

`ObeyTimeoutError` is also a `TimeoutError`, and `ObeyCanceledError` marks a
cancellation. A send that may or may not have reached the daemon fails with
`indeterminate_acceptance`. Resend it with the same key. If the installed Obey
cannot do what you asked, the call fails with `unsupported_protocol` or
`unsupported_capability` before anything is created.

## Platform support

| Platform | Status |
| --- | --- |
| Linux | Tested, including against the released Obey 0.15.0 |
| macOS | Tested on macOS 26.5 arm64 with Python 3.11 and 3.13, including against an installed Obey CLI 0.12.0 with a 0.13.0 development daemon ([evidence](https://github.com/Obedience-Corp/obey-python-sdk/blob/main/docs/native-macos-evidence.md)) |
| Windows | Not yet verified. On timeout or close the CLI is killed without a graceful shutdown step |

## Source and API reference

- [Source on GitHub](https://github.com/Obedience-Corp/obey-python-sdk)
- [Package on PyPI](https://pypi.org/project/obey-sdk/)
- [Examples](https://github.com/Obedience-Corp/obey-python-sdk/tree/main/examples)
- [Sessions and recovery](https://github.com/Obedience-Corp/obey-python-sdk/blob/main/docs/lifecycle.md)
- [Error codes](https://github.com/Obedience-Corp/obey-python-sdk/blob/main/docs/errors.md)
- [Compatibility](https://github.com/Obedience-Corp/obey-python-sdk/blob/main/docs/compatibility.md)
