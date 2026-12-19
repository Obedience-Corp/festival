---
title: "obey wrap shims"
linkTitle: "obey wrap shims"
description: "Write, remove, and check the PATH shims that wrap claude, codex, and grok"
---

## obey wrap shims

Write, remove, and check the PATH shims that wrap claude, codex, and grok

### Synopsis

A shim is a small sh script named claude, codex, or grok. With its directory first on PATH, typing the name runs the real provider under 'obey wrap' even under a function or alias of the same name, and runs the provider directly when the launch is not interactive or anything about the wrapper is in doubt.

Every subcommand takes --dir, an absolute path. With --json the result is one JSON object on stdout; the exit status is 0 only when the object's ok field is true.

### Options

```
  -h, --help   help for shims
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey wrap](../obey_wrap/)	 - Run an interactive command with an Obey-owned PTY
* [obey wrap shims check](../obey_wrap_shims_check/)	 - Report whether the shims in a directory are current
* [obey wrap shims ensure](../obey_wrap_shims_ensure/)	 - Write or refresh the shims in a directory and touch their stamp
* [obey wrap shims remove](../obey_wrap_shims_remove/)	 - Delete the marked shims in a directory, and the directory when ensure created it and it is then empty
