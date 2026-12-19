---
title: "obey machines pair"
linkTitle: "obey machines pair"
description: "Pair with a machine from machines.yaml"
---

## obey machines pair

Pair with a machine from machines.yaml

### Synopsis

Fetch the machine's daemon identity, show its fingerprint for you to confirm, then
ask it for a peer credential. A machine on the same Tailscale account, reached at
its Tailscale address, approves the request at once by default; otherwise its owner
approves it with obey devices approve. The credential only lets this daemon read
what that machine reports; it cannot run sessions there.

Examples:
  obey machines pair studio
  obey machines pair gpu-box --transport ssh-tunnel --port 47443

```
obey machines pair <machine-id> [flags]
```

### Options

```
  -h, --help               help for pair
      --port int           the machine's obey network port (default 47443)
      --replace            pair again with a machine that is already paired
      --transport string   how to reach the machine: direct or ssh-tunnel (default "direct")
      --yes                skip the fingerprint confirmation
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey machines](../obey_machines/)	 - Pair with other machines' obey daemons
