---
title: "obey providers models"
linkTitle: "obey providers models"
description: "Read a daemon provider's model catalog"
---

## obey providers models

Read a daemon provider's model catalog

```
obey providers models <provider> [flags]
```

### Options

```
  -h, --help                   help for models
      --json                   emit a versioned provider-discovery JSON document
      --protocol-version int   provider-discovery protocol version (requires --json) (default 1)
      --refresh                explicitly refresh the selected provider's catalog cache
      --timeout duration       deadline for the complete discovery request (default 5s)
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey providers](../obey_providers/)	 - List configured providers
