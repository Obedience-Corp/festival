---
title: "obey machines unpair"
linkTitle: "obey machines unpair"
description: "Forget a paired machine on this side"
---

## obey machines unpair

Forget a paired machine on this side

### Synopsis

Remove the stored credential for a machine. The other machine's owner still sees
this daemon as a paired device until they run obey devices revoke there.

```
obey machines unpair <machine-id> [flags]
```

### Options

```
  -h, --help   help for unpair
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey machines](../obey_machines/)	 - Pair with other machines' obey daemons
