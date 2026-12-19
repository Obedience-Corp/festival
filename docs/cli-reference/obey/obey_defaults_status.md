---
title: "obey defaults status"
linkTitle: "obey defaults status"
description: "Report carried defaults and comparison availability"
---

## obey defaults status

Report carried defaults and comparison availability

### Synopsis

Print the defaults carried by this binary: artifact versions, content hashes,
and their purpose. The starter model set is computed for this node's budget.

This release has no published-defaults source, so it cannot determine whether
newer defaults exist. The JSON published_known field reports that limitation.
This command is read-only.

```
obey defaults status [flags]
```

### Options

```
  -h, --help   help for status
      --json   emit the report as JSON
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey defaults](../obey_defaults/)	 - Inspect the shipped defaults this binary carries
