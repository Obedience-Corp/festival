---
title: "obey pools edit"
linkTitle: "obey pools edit"
description: "Change a pool's settings or one member"
---

## obey pools edit

Change a pool's settings or one member

### Synopsis

Change a pool's settings, or with a member, that member. Only the flags
you pass change; everything else stays as stored. Each change prints as
old -> new.

Pool settings: --floor, --stream-idle-timeout ("" restores the default, 0s
turns the stall watchdog off) and --auto-add (present adds a paired machine
that already has the pool's model loaded when every slot is busy; off, the
default, only suggests it).

Member settings: --slots (0 uses calibration), --context, --model, --endpoint,
--transport, --port (the runtime port on the node for an ssh-tunnel member),
and --enable or --disable.

--disable stops new sessions going to the member. Idle sessions on it move to
a ready member, and one with history only to a member with the same runtime.
A session that cannot move stays: on a direct member its turns keep running
there, and on an ssh-tunnel member they fail, because obey closes the tunnel
to a member that is off. When sessions stay, obey says how many and how to
turn the member back on.

When the edit makes a member's calibration stale, obey prints the calibrate
command to run; it does not calibrate on its own.

```
obey pools edit <name> [member] [flags]
```

### Options

```
      --auto-add string              present adds a paired machine that already has the model loaded when the pool is full; off only suggests machines
      --context int                  pinned context tier in tokens
      --disable                      stop placing new sessions on the member
      --enable                       let the member take work
      --endpoint string              runtime endpoint URL for a direct member
      --floor float                  minimum tokens per second per session; 0 restores the default of 20
  -h, --help                         help for edit
      --json                         emit the result as JSON
      --model string                 model name as the member's runtime lists it
      --placement string             pack fills the fastest members first (default); spread prefers the least loaded member and machine
      --port int                     runtime port on the node for an ssh-tunnel member
      --slots int                    concurrent sessions the member takes; 0 uses calibration
      --stream-idle-timeout string   how long a turn's stream may stay silent, such as 120s; "" restores the default, 0s turns it off
      --transport string             how obey reaches the member: ssh-tunnel or direct
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey pools](../obey_pools/)	 - Run one model on several machines and manage the pool
