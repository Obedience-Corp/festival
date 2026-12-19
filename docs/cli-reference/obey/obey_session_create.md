---
title: "obey session create"
linkTitle: "obey session create"
description: "Create a new agent session"
---

## obey session create

Create a new agent session

### Synopsis

Create a new agent session with explicit provider/model and creation controls.
No prompt is sent. Use obey run for a single prompt, obey launch for a provider
with its configured model, or obey chat for an interactive conversation.

By default the session is provider-backed: the daemon launches the configured
provider/model process. Use --external to register an external agent session
instead. External sessions are tracked for their lifecycle (created, running,
stopped) and event history; the daemon does not launch a model process. Input
delivery requires a verified bridged input channel. Without one, session send
records a durable note labeled undelivered; it does not inject input or promise
that the external provider will see it.

```
obey session create [flags]
```

### Examples

```
  # Provider-backed session
  obey session create --provider claude-code --model sonnet --agent builder

  # External session (no model process; safe for testing)
  obey session create --external --provider external --model cli-audit \
    --agent audit --mode discussion
```

### Options

```
  -a, --agent string              agent name
      --agent-profile string      operator-owned authority profile for the session
  -c, --campaign string           campaign name or UUID (defaults to the campaign at the current working directory)
      --config string             session config (JSON string)
      --external                  register an external agent session (no model process launched; safe for testing)
      --festival string           festival ID
  -h, --help                      help for create
      --json                      emit versioned persistent session creation records
      --min-context string        smallest context window the session needs, for example 65536 or 64k; a pool session is placed only on members that hold it
      --mode string               initial execution mode (for example: autonomous, supervised, plan, discussion, fest)
  -m, --model string              model name (CLI providers may use their configured default)
      --protocol-version int      machine create protocol version (requires --json) (default 1)
  -p, --provider string           AI provider (required)
      --reasoning-effort string   reasoning effort (stored as obey.reasoning_effort): none, low, medium, high, xhigh, or max; refused for providers that cannot apply it
      --task string               task ID
      --timer-owner string        share timers with every session in the campaign with this owner
      --timer-prompts-to-client   send a due timer's prompt to the client as an event instead of running it as a turn
  -w, --workdir string            working directory
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey session](../obey_session/)	 - Manage agent sessions
