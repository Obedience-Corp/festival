---
title: "obey wrap shims ensure"
linkTitle: "obey wrap shims ensure"
description: "Write or refresh the shims in a directory and touch their stamp"
---

## obey wrap shims ensure

Write or refresh the shims in a directory and touch their stamp

```
obey wrap shims ensure --dir <absolute directory> [flags]
```

### Options

```
      --dir string    directory that holds the shims (absolute path)
  -h, --help          help for ensure
      --json          print one JSON object instead of text
      --obey string   absolute path of the obey binary the shims run (default: this binary)
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey wrap shims](../obey_wrap_shims/)	 - Write, remove, and check the PATH shims that wrap claude, codex, and grok
