---
title: "obey session compact"
linkTitle: "obey session compact"
description: "Compact a session's context"
---

## obey session compact

Compact a session's context

### Synopsis

Compact a session's context.

Between replies, obey summarises the saved conversation with the session's own
model and carries on from the summary. The command waits for that to finish and
prints the size before and after. The saved transcript is not changed; only what
the model is sent next.

During a reply, this instead sets a flag the RUNNING turn consumes at its next
tool round. It does not compact anything by itself in that case, and the command
says so.

A compaction is refused, never queued, when a message is waiting in the
session's queue or another compaction is already running. A message sent while a
compaction runs is queued and starts when it ends.

Not every session can be compacted. A session that wraps an external agent keeps
its own context, and the daemon refuses with the reason rather than accepting a
request it will never act on.

```
obey session compact [session-selector] [flags]
```

### Examples

```
  # Compact the current session
  obey session compact

  # Compact a specific one
  obey session compact 7fcde681
```

### Options

```
  -c, --campaign string   campaign name or UUID
  -h, --help              help for compact
      --json              output the result as JSON
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey session](../obey_session/)	 - Manage agent sessions
