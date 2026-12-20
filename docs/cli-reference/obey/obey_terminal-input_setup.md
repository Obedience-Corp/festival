---
title: "obey terminal-input setup"
linkTitle: "obey terminal-input setup"
description: "Configure the packaged Linux PTY helper without restarting sessions"
---

## obey terminal-input setup

Configure the packaged Linux PTY helper without restarting sessions

```
obey terminal-input setup [flags]
```

### Options

```
      --authorize   Request administrator authorization for the narrow helper installer
      --check       Inspect only; never prompt or install
  -h, --help        help for setup
      --json        Report structured setup status on stdout
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey terminal-input](../obey_terminal-input/)	 - Set up and inspect existing Linux terminal input
