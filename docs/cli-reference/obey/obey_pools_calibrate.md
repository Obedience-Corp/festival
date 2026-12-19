---
title: "obey pools calibrate"
linkTitle: "obey pools calibrate"
description: "Measure pool members and set their slots from the pool floor"
---

## obey pools calibrate

Measure pool members and set their slots from the pool floor

### Synopsis

Measure each member's per-session decode speed at 1, 2, 4, 6 and 8
concurrent requests, find how many requests its runtime serves at once, and set
its slots to the most sessions that stay at or above the pool floor.

Calibration takes the member's slots while it runs, so live sessions on that
member queue until it finishes. --when-idle waits until the member has no
turns in flight. A slots value in config always wins over calibration.

```
obey pools calibrate <pool> [member] [flags]
```

### Options

```
  -h, --help        help for calibrate
      --json        emit the results as JSON
      --when-idle   wait until the member has no turns in flight
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey pools](../obey_pools/)	 - Run one model on several machines and manage the pool
