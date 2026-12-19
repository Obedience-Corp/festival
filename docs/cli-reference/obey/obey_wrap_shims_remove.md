---
title: "obey wrap shims remove"
linkTitle: "obey wrap shims remove"
description: "Delete the marked shims in a directory, and the directory when ensure created it and it is then empty"
---

## obey wrap shims remove

Delete the marked shims in a directory, and the directory when ensure created it and it is then empty

```
obey wrap shims remove --dir <absolute directory> [flags]
```

### Options

```
      --dir string   directory that holds the shims (absolute path)
  -h, --help         help for remove
      --json         print one JSON object instead of text
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey wrap shims](../obey_wrap_shims/)	 - Write, remove, and check the PATH shims that wrap claude, codex, and grok
