---
title: "obey wrap shims check"
linkTitle: "obey wrap shims check"
description: "Report whether the shims in a directory are current"
---

## obey wrap shims check

Report whether the shims in a directory are current

```
obey wrap shims check --dir <absolute directory> [flags]
```

### Options

```
      --dir string    directory that holds the shims (absolute path)
  -h, --help          help for check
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
