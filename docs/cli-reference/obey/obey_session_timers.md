---
title: "obey session timers"
linkTitle: "obey session timers"
description: "List the timers a session's model set"
---

## obey session timers

List the timers a session's model set

### Synopsis

List the pending timers a session's model set with its timer tool, soonest
first. Sessions created with the same --timer-owner share timers.

```
obey session timers <session> [flags]
```

### Examples

```
  obey session timers 1a2b3c4d
  obey session timers id:<session-id> --campaign my-campaign --json
```

### Options

```
  -c, --campaign string   campaign name or UUID (defaults to the campaign at the current working directory)
      --errors-json       emit structured read failures (requires --json)
  -h, --help              help for timers
      --json              output the timers as JSON
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey session](../obey_session/)	 - Manage agent sessions
