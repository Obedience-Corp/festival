---
title: "obey runtime tune"
linkTitle: "obey runtime tune"
description: "Show runtime settings that would add pool capacity (changes nothing)"
---

## obey runtime tune

Show runtime settings that would add pool capacity (changes nothing)

### Synopsis

Read each pool member's calibration and show, for a runtime that serves
fewer requests at once than the pool floor allows, the gain and the exact
setting to change. Nothing is changed. Run obey pools calibrate first.

```
obey runtime tune [pool] [flags]
```

### Options

```
  -h, --help   help for tune
      --json   emit the advice as JSON
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey runtime](../obey_runtime/)	 - Inspect and tune local model runtimes
