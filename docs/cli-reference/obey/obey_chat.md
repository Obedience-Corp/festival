---
title: "obey chat"
linkTitle: "obey chat"
description: "Open the conversation workspace"
---

## obey chat

Open the conversation workspace

### Synopsis

Open a conversation workspace with New and Sessions. An explicit selector opens exactly that session; otherwise a saved current session is selected when available. Opening chat creates no session, and an arbitrary sole session is never selected automatically.

Use F2 for Sessions, F3 for New and F4 for model settings. The first explicit send in New creates the session with the displayed settings. Switching conversations preserves local drafts and never stops another session. Ctrl+C twice quits this client; the notice explains which local drafts and queues would be lost.

```
obey chat [session-selector] [flags]
```

### Examples

```
  obey chat
  obey chat @builder
  obey chat 09c227db-1a2b
```

### Options

```
  -c, --campaign string   camp name or UUID (defaults to current directory's camp)
  -h, --help              help for chat
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey](../obey/)	 - CLI for managing your agentic organization
