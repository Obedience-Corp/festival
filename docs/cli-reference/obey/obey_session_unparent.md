---
title: "obey session unparent"
linkTitle: "obey session unparent"
description: "Remove a session's parent relationship"
---

## obey session unparent

Remove a session's parent relationship

### Synopsis

Remove the parent link so this session is no longer stopped with its parent. The session keeps running. This does not leave a chat or activity stream.

```
obey session unparent <session-id> [flags]
```

### Options

```
  -c, --campaign string   camp name or UUID (defaults to the camp at the current working directory)
  -h, --help              help for unparent
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey session](../obey_session/)	 - Manage agent sessions
