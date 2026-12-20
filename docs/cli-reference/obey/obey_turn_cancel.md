---
title: "obey turn cancel"
linkTitle: "obey turn cancel"
description: "Cancel exactly one durable turn"
---

## obey turn cancel

Cancel exactly one durable turn

```
obey turn cancel TURN [flags]
```

### Options

```
  -c, --campaign string        explicit camp name or UUID
  -h, --help                   help for cancel
      --json                   emit versioned cancellation acknowledgement
      --protocol-version int   machine protocol version (requires --json) (default 1)
      --session string         raw exact session ID
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey turn](../obey_turn/)	 - Inspect and recover durable turns
