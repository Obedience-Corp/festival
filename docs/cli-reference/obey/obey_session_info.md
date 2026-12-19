---
title: "obey session info"
linkTitle: "obey session info"
description: "Show detailed session information"
---

## obey session info

Show detailed session information

```
obey session info [session-selector] [flags]
```

### Options

```
  -c, --campaign string   campaign name or UUID (defaults to the campaign at the current working directory)
      --errors-json       emit structured read failures (requires --json)
  -h, --help              help for info
      --json              output session info as JSON
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey session](../obey_session/)	 - Manage agent sessions
