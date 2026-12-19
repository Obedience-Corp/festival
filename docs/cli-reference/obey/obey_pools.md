---
title: "obey pools"
linkTitle: "obey pools"
description: "Run one model on several machines and manage the pool"
---

## obey pools

Run one model on several machines and manage the pool

### Synopsis

A pool is one provider name that stands for the same model served by several
machines. Sessions name the pool; obey places each one on a member, queues
turns per member, and moves idle sessions off a member that fails.

With no subcommand, obey pools shows every pool, and obey pools <name> shows one.
On a terminal they open a live view where you create pools, add machines,
change settings, turn machines off and on, calibrate and remove them; piped,
they print the status once, as obey pools status does.

Members are Ollama or llama.cpp runtimes on this machine or on machines in
~/.obey/machines.yaml. A member on another machine is reached through an ssh
tunnel by default, so its runtime can listen on that machine's loopback.
create and add calibrate the new member; obey pools calibrate measures members
again.

```
obey pools [name] [flags]
```

### Options

```
  -h, --help   help for pools
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey](../obey/)	 - CLI for managing your agentic organization
* [obey pools add](../obey_pools_add/)	 - Add a member to a pool
* [obey pools calibrate](../obey_pools_calibrate/)	 - Measure pool members and set their slots from the pool floor
* [obey pools create](../obey_pools_create/)	 - Create a pool with its first member
* [obey pools edit](../obey_pools_edit/)	 - Change a pool's settings or one member
* [obey pools remove](../obey_pools_remove/)	 - Remove a member from a pool
* [obey pools status](../obey_pools_status/)	 - Probe pool members and show their build, slots and health
