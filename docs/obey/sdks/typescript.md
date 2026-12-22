---
title: "Obey TypeScript SDK"
description: "Install the Obey TypeScript SDK for Node.js, run a prompt, keep a durable job across restarts, answer tool approvals, stream answers, and handle errors."
weight: 9
---

# Obey TypeScript SDK

Run prompts, keep durable sessions, and follow agent work from a Node.js
program. Read the [SDK overview]({{< ref "/obey/sdks" >}}) first for the shared
concepts.

## Install

```sh
npm install @obedience-corp/obey-sdk
```

TypeScript projects also need Node's types:

```sh
npm install -D @types/node
```

## Requirements

- Node.js 24 or later. The package is ESM-only and has no runtime
  dependencies. It runs in Node, not in a browser, because it starts the `obey`
  CLI as a child process.
- In TypeScript, `moduleResolution` set to `nodenext`, `node16`, or `bundler`.
- The `obey` CLI on your `PATH`, installed with `festival install obey`.
- A running Obey daemon with a camp, a provider, and a model configured. The
  SDK never starts or configures the daemon.
- Obey 0.12.0 or later for sessions, approvals, and observation, and 0.13.0
  or later for session timers.
- Obey 0.15.0 or later for pools, paired machines, usage totals, and
  `minContext`.

## Quick start

Use the names of a camp, provider, and model from your Obey configuration.

```ts
import { ObeyClient } from "@obedience-corp/obey-sdk";

await using client = ObeyClient.fromPath({ camp: "my-camp" });

const result = await client.runPrompt("Summarize the README in this camp", {
  provider: "my-provider",
  model: "my-model",
});
console.log(result.text);
```

`runPrompt` creates a session, waits for the answer, and stops the session.
`await using` closes the client when the block ends. Closing never stops work
in the daemon.

## What you can do

| Task | Method |
| --- | --- |
| Run one prompt | `client.runPrompt`, `client.streamPrompt` |
| Start or reopen a durable session | `client.createSession`, `client.openSession` |
| Send work and wait for the result | `session.send`, `turn.wait`, `turn.state` |
| Recover a turn after a restart | `client.openTurn`, or `session.send` again with the same `idempotencyKey` |
| Answer tool approvals | `session.pendingApprovals`, `session.respondApproval` |
| Watch activity | `session.attach`, `client.observe` |
| Read history | `session.transcript` |
| Manage timers the model set | `session.timers`, `session.cancelTimer`, `timer_fired` events |
| Stop work | `turn.cancel`, `session.stop` |
| List providers and models | `client.providers`, `client.models`, `client.refreshModels`, `client.preflight` |
| Read pool health and free slots | `client.pools` |
| List paired machines and what they last reported | `client.machines`, `client.machineStatus` |
| Add up tokens and cost | `client.usageRollup` |
| Check whether a provider keeps what it is sent on this machine | `ProviderInfo.onDevice` |
| Check the installed Obey | `client.capabilities`, `client.refreshCapabilities`, `client.status` |

Every method takes `signal?: AbortSignal` for cancellation. Aborting a call
ends the `obey` child process, not the work in the daemon.

## Run a durable job

This job survives a restart. It saves the prompt and an idempotency key to
`job.json` before sending, and saves the session as soon as it exists. Stop the
program at any point and run it again: the daemon returns the turn it already
accepted instead of running the prompt twice.

```ts
// A job that survives a restart. The job's state is saved before each step that the daemon
// records, so running this again after a crash picks up the same session and the same turn.
import { randomUUID } from "node:crypto";
import { existsSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { ObeyClient, type SessionRef } from "@obedience-corp/obey-sdk";

const camp = process.env.OBEY_CAMP ?? "my-camp";
const provider = process.env.OBEY_PROVIDER ?? "my-provider";
const model = process.env.OBEY_MODEL ?? "my-model";
const statePath = process.env.JOB_STATE ?? "job.json";

interface Job {
  prompt: string;
  key: string;
  session?: SessionRef;
}

const save = (job: Job) => writeFileSync(statePath, JSON.stringify(job));
const job: Job = existsSync(statePath)
  ? (JSON.parse(readFileSync(statePath, "utf8")) as Job)
  : { prompt: "Write release notes for the latest commit", key: randomUUID() };
save(job);

await using client = ObeyClient.fromPath({ camp });

let session = job.session ? await client.openSession(job.session) : undefined;
if (session === undefined) {
  session = await client.createSession({ provider, model });
  job.session = session.ref;
  save(job);
}

// The same key on the same session returns the turn the daemon already accepted.
const turn = await session.send(job.prompt, { idempotencyKey: job.key });
const result = await turn.wait();
console.log(result.text);

await session.stop();
rmSync(statePath);
```

The examples read `OBEY_CAMP`, `OBEY_PROVIDER`, and `OBEY_MODEL` from the
environment. Session creation is never retried for you, so save the session
reference as soon as you have it.

## Answer tool approvals

In `supervised` mode, each gated tool call waits for your decision. This
program approves calls to two tools and denies the rest while the turn runs.

```ts
// A supervised session: each tool call waits until you approve or deny it.
import { setTimeout as sleep } from "node:timers/promises";
import { ObeyClient } from "@obedience-corp/obey-sdk";

const camp = process.env.OBEY_CAMP ?? "my-camp";
const provider = process.env.OBEY_PROVIDER ?? "my-provider";
const model = process.env.OBEY_MODEL ?? "my-model";

// Your own policy goes here; a real app might ask a person instead.
const allowed = new Set(["read_file", "list_files"]);

await using client = ObeyClient.fromPath({ camp });
const session = await client.createSession({ provider, model, mode: "supervised" });
const turn = await session.send("List the files in this camp and summarize them");

let finished = false;
const result = turn.wait().finally(() => {
  finished = true;
});
while (!finished) {
  for (const approval of await session.pendingApprovals()) {
    const approve = allowed.has(approval.toolName);
    console.log(`${approve ? "approve" : "deny"} ${approval.toolName} ${approval.arguments}`);
    await session.respondApproval({
      callId: approval.callId,
      approve,
      ...(approve ? {} : { reason: "not on the allow list" }),
    });
  }
  await Promise.race([result.catch(() => {}), sleep(1000)]);
}
console.log((await result).text);
await session.stop();
```

A real program might ask a person instead of using a fixed list.

## Stream a response

`streamPrompt` returns events as they arrive.

```ts
import { ObeyClient } from "@obedience-corp/obey-sdk";

await using client = ObeyClient.fromPath({ camp: "my-camp" });

const stream = await client.streamPrompt("Explain how this project is built", {
  provider: "my-provider",
  model: "my-model",
});
for await (const event of stream) {
  if (event.kind === "message_delta") {
    process.stdout.write(event.delta?.text ?? "");
  }
}
const result = await stream.result();
console.log(`\n${result.usage.outputTokens} output tokens`);
```

Some providers only return the final answer. Then the stream has no
`message_delta` events, and `stream.fidelity` is `"final_only"`.

## Run on a model pool

A [model pool]({{< ref "/obey/model-pools" >}}) spreads work over the machines in it.
To run on one, pass the pool's name as both the provider and the model.

```ts
import { ObeyClient } from "@obedience-corp/obey-sdk";

const pool = "team-pool";

await using client = ObeyClient.fromPath({ camp: "my-camp" });

const { pools } = await client.pools(pool);
for (const status of pools) {
  for (const member of status.members) {
    console.log(`${member.id}: ${member.health}, ${member.availableSlots} slots free`);
  }
}

const result = await client.runPrompt("Summarize the current project", {
  provider: pool,
  model: pool,
  minContext: 16_384,
});
console.log(result.text);
console.log(`served by ${result.poolMember} on ${result.node}`);

const usage = await client.usageRollup({ since: "24h", by: ["machine"] });
for (const row of usage.rows) {
  console.log(row.machine, row.tokensInput, row.tokensOutput);
}
```

`minContext` is the smallest context window, in tokens, the session needs. A pool
session is placed only on members that have it. If none do, the call fails
before a session is created.

`Result.poolMember` and `Result.node` name the pool member and machine
that served the turn. `turn.wait` sets them for every turn that ran on a pool.
For `runPrompt` and `streamPrompt` without a camp, this needs SDK 0.4.1 and
Obey 0.15.2 or later. They are empty for hosted providers.

Usage can be grouped by model, provider, machine, pool member, or agent. If a
paired machine could not be read, it is listed in `usage.unavailable`.

## Handle errors

Every error the SDK throws is an `ObeyError` with a `code`. Check for it with
`isObeyError`.

```ts
import { isObeyError, ObeyClient } from "@obedience-corp/obey-sdk";

await using client = ObeyClient.fromPath({ camp: "my-camp" });

try {
  const result = await client.runPrompt("Say hello", {
    provider: "my-provider",
    model: "my-model",
    signal: AbortSignal.timeout(60_000),
  });
  console.log(result.text);
} catch (error) {
  if (isObeyError(error) && error.code === "timeout") {
    console.error("No answer within a minute");
  } else {
    throw error;
  }
}
```

A send that may or may not have reached the daemon fails with
`indeterminate_acceptance`. Resend it with the same key. If the installed Obey
cannot do what you asked, the call fails with `unsupported_protocol` or
`unsupported_capability` before anything is created.

## Platform support

| Platform | Status |
| --- | --- |
| Linux | Tested against stable Obey 0.15.0 ([evidence](https://github.com/Obedience-Corp/obey-typescript-sdk/blob/main/docs/integration-evidence.md)) |
| macOS | Tested on macOS 26.5 arm64, Node.js 24.12, Obey CLI 0.12.0 ([evidence](https://github.com/Obedience-Corp/obey-typescript-sdk/blob/main/docs/integration-evidence.md)) |
| Windows | Unverified; graceful shutdown is unsupported |

## Source and API reference

- [Source on GitHub](https://github.com/Obedience-Corp/obey-typescript-sdk)
- [Package on npm](https://www.npmjs.com/package/@obedience-corp/obey-sdk)
- [Guide and API overview](https://github.com/Obedience-Corp/obey-typescript-sdk/blob/main/docs/guide.md)
- [Examples](https://github.com/Obedience-Corp/obey-typescript-sdk/tree/main/examples)
- [Compatibility](https://github.com/Obedience-Corp/obey-typescript-sdk/blob/main/docs/compatibility.md)
