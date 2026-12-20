---
title: "obey providers check"
linkTitle: "obey providers check"
description: "Check a selected daemon route without inference"
---

## obey providers check

Check a selected daemon route without inference

```
obey providers check <provider> [flags]
```

### Options

```
  -h, --help                   help for check
      --json                   emit a versioned provider-discovery JSON document
      --model string           model ID to check (defaults to the profile default)
      --protocol-version int   provider-discovery protocol version (requires --json) (default 1)
      --require-live-events    require incremental machine-run events
      --timeout duration       deadline for the complete discovery request (default 5s)
      --tools string           required tool policy: daemon or off (default "daemon")
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey providers](../obey_providers/)	 - List configured providers
