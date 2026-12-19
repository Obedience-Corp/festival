---
title: "obey session move"
linkTitle: "obey session move"
description: "Move a pool session to another member of its pool"
---

## obey session move

Move a pool session to another member of its pool

### Synopsis

Rebind an idle session on a model pool to a different member.

The session keeps its id and its conversation. The next turn re-reads the
conversation on the new member, which costs one cold prefill. A session with
history can only move to a member of the same runtime (Ollama or llama.cpp).
Without --to, obey picks the best member other than the current one.

```
obey session move <session-selector> [flags]
```

### Examples

```
  obey session move 7fcde681
  obey session move 7fcde681 --to gpu-box
```

### Options

```
  -c, --campaign string   campaign name or UUID (defaults to the campaign at the current working directory)
  -h, --help              help for move
      --json              output the result as JSON
      --to string         member to move to (omit to let obey pick)
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey session](../obey_session/)	 - Manage agent sessions
