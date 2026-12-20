---
title: "obey machines status"
linkTitle: "obey machines status"
description: "Show what each paired machine has and is doing"
---

## obey machines status

Show what each paired machine has and is doing

### Synopsis

Show each paired machine as the daemon last saw it: whether it can be reached,
the runtimes on it with the models present and loaded (and their loaded
context), what it is serving now, its memory, and its usage over the last day.
The daemon refreshes this every 30 seconds while a machine is paired. Until it
has, this checks that each machine can be reached.

```
obey machines status [machine-id] [flags]
```

### Options

```
  -h, --help   help for status
      --json   emit machine-readable JSON
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey machines](../obey_machines/)	 - Pair with other machines' obey daemons
