---
title: "obey machines"
linkTitle: "obey machines"
description: "Pair with other machines' obey daemons"
---

## obey machines

Pair with other machines' obey daemons

### Synopsis

Pair this daemon with the obey daemon on another machine so the two can share
information, such as what each one is running. Pairing happens once: you confirm
the machine's identity, and the machine's owner approves with obey devices approve
unless that machine trusts your Tailscale account, which it does by default.
Machines come from machines.yaml, the same file pools use.

Examples:
  obey machines pair studio
  obey machines pair gpu-box --transport ssh-tunnel
  obey machines list
  obey machines status laptop
  obey machines unpair studio

```
obey machines [flags]
```

### Options

```
  -h, --help   help for machines
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey](../obey/)	 - CLI for managing your agentic organization
* [obey machines list](../obey_machines_list/)	 - List paired machines
* [obey machines pair](../obey_machines_pair/)	 - Pair with a machine from machines.yaml
* [obey machines status](../obey_machines_status/)	 - Show what each paired machine has and is doing
* [obey machines unpair](../obey_machines_unpair/)	 - Forget a paired machine on this side
