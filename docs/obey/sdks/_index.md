---
title: "Obey SDKs"
description: "Build Go, Python, and TypeScript programs on the Obey daemon: run prompts, keep durable sessions, answer tool approvals, and watch a camp."
weight: 9
hideChildList: true
---

# Obey SDKs

The Obey SDKs let your own program drive the Obey daemon. With them you can:

- Run a prompt on any provider and model the daemon has configured.
- Keep a session that outlives your process, and send it more work later.
- Resend a turn safely after a crash, without running the work twice.
- Approve or deny a tool call before it runs.
- List and cancel the timers an agent sets.
- Watch activity across a camp, including sessions people started in their own terminal.
- Fill a provider and model picker in your own UI.
- Run on a model pool, see which machine served each turn, and add up usage.

Each SDK runs the installed `obey` CLI as its transport. Your program never
talks to a provider directly, and it never reads provider credentials. Those
stay in Obey's own store.

The SDKs are open source under Apache-2.0. The Obey daemon is proprietary and
is installed separately with the Festival installer.

## Why build on the daemon

Say your service accepts a request, starts an agent on it, and is redeployed
halfway through. If you call a model API or an agent CLI yourself, you have to
write the supervision, the retry rules, the queue, the approval plumbing, and
an adapter for each provider.

With an SDK, the daemon holds that state for you:

- A session you create belongs to the daemon. It keeps running when your
  process exits. Only an explicit stop ends it.
- Each accepted turn is saved in the daemon's database before the provider is
  called.
- A turn sent while another is running is queued, not rejected.
- If the daemon cannot tell whether interrupted work took effect, it marks the
  turn as needing recovery and says so. It never replays the work on its own.
- One call shape reaches every provider profile you configured: agent CLIs,
  local model runtimes, and HTTP model endpoints.

## Choose an SDK

All three cover the same tasks and follow the same rules. Pick the one that
matches your program's language.

| SDK | Package | Needs |
| --- | --- | --- |
| [Go]({{< ref "/obey/sdks/go" >}}) | `github.com/Obedience-Corp/obey-go-sdk` | Go 1.24 or later |
| [Python]({{< ref "/obey/sdks/python" >}}) | `obey-sdk` on PyPI, imported as `obey` | Python 3.11 or later |
| [TypeScript]({{< ref "/obey/sdks/typescript" >}}) | `@obedience-corp/obey-sdk` on npm | Node.js 24 or later |

None of the SDKs has runtime dependencies beyond its language's standard library.
All three are 0.x releases, so the API may change in a minor version.

To build an agent people can talk to, use the
[Obey Voice Python SDK]({{< ref "/obey/sdks/voice-python" >}}). It is a separate
package that runs Obey Voice and doesn't need the daemon.

## What you need

- The `obey` CLI on your `PATH`. Install it with `festival install obey`. See
  [Get started with Obey]({{< ref "/obey/getting-started" >}}).
- A running Obey daemon with a camp, a provider, and a model configured. The
  SDKs never start, stop, or configure the daemon.
- Obey 0.12.0 or later for sessions, approvals, and observation. Older
  releases only run one-shot prompts.
- Obey 0.13.0 or later for session timers.
- Obey 0.15.0 or later for model pools, paired machines, and usage totals.

Check what you have with `obey --version`.

## Concepts

These terms mean the same thing in every SDK.

### Camp

The workspace a set of sessions belongs to. You pass a camp name when
you create a client. Activity you observe is scoped to one camp.

### Session

A conversation the daemon owns. A one-shot prompt creates a
session and stops it when the answer arrives. A session you create yourself
stays alive until you stop it. Closing your client only detaches from it.

### Turn

One prompt sent to a session, and the work it causes. Sending
returns as soon as the daemon accepts the turn. Accepted is not finished: you
wait on the turn to get its result, now or after a restart.

### Idempotency key

A string you attach to each send. Sending again on the
same session with the same key returns the turn the daemon already accepted
instead of running new work. Save your key before you send, so a restarted
process can resend with it.

### Approvals

In `supervised` mode, a gated tool call waits until your
program approves or denies it. The SDKs never approve anything for you.

### Timers

An agent can set a timer that fires later. You can list and cancel
a session's timers, and you can ask the daemon to hand a due timer's prompt to
your code instead of running it.

### Capability checks

Before each operation, the SDK reads what the installed
CLI and daemon advertise. If they cannot do what you asked, the call fails with
`unsupported_protocol` or `unsupported_capability` before anything is created.
The SDKs never guess support from a version number.

### Error codes

Every SDK error carries a stable string `code`, plus the
session, turn, and idempotency key you need to recover. The codes you will
handle most often:

| Code | Meaning | What to do |
| --- | --- | --- |
| `binary_not_found` | The `obey` executable was not found. | Install Obey, or create the client with the path to `obey`. |
| `unsupported_protocol` | The installed CLI does not support the operation. | Upgrade Obey. Nothing was created. |
| `unsupported_capability` | The running daemon does not support the operation. | Upgrade Obey. Nothing was created. |
| `timeout` | Your deadline passed. | The daemon may still be working. Reopen the turn to check. |
| `canceled` | The call or the turn was canceled. | Check the turn's state before sending again. |
| `indeterminate_acceptance` | A send may or may not have reached the daemon. | Resend with the same idempotency key. |
| `recovery_required` | The daemon cannot tell whether interrupted work ran. | Inspect the turn. The SDK will not replay it. |
| `closed_client` | The client was closed. | Create a new client. |

Each language page links to the full list.

## Next steps

- [Go SDK]({{< ref "/obey/sdks/go" >}})
- [Python SDK]({{< ref "/obey/sdks/python" >}})
- [TypeScript SDK]({{< ref "/obey/sdks/typescript" >}})
- [Obey Voice Python SDK]({{< ref "/obey/sdks/voice-python" >}})
