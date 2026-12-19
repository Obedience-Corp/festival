---
title: "obey session cancel-timer"
linkTitle: "obey session cancel-timer"
description: "Cancel one of a session's timers"
---

## obey session cancel-timer

Cancel one of a session's timers

```
obey session cancel-timer <session> <timer-number> [flags]
```

### Examples

```
  obey session cancel-timer 1a2b3c4d 3
```

### Options

```
  -c, --campaign string   campaign name or UUID (defaults to the campaign at the current working directory)
      --errors-json       emit structured read failures (requires --json)
  -h, --help              help for cancel-timer
      --json              output the cancelled timer as JSON
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey session](../obey_session/)	 - Manage agent sessions
