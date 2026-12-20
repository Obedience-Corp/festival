---
title: "obey pools create"
linkTitle: "obey pools create"
description: "Create a pool with its first member"
---

## obey pools create

Create a pool with its first member

### Synopsis

Create a pool with one member. [node] is local, the default, or a machine
id from ~/.obey/machines.yaml.

On this machine, obey reads the runtime at --endpoint (default
http://127.0.0.1:11434) and picks the model whose family or name contains the
pool name; --model picks one by name.

On another machine, or with --port, obey looks for runtimes there as obey
pools add does: ports 11434, 12434, 12500 and 8080, or --port, through one
temporary ssh tunnel for a remote node. The member is reached through an ssh
tunnel, so the host must accept non-interactive ssh. With --endpoint and
--transport direct, obey reaches the runtime at that URL instead.

```
obey pools create <name> [node] [flags]
```

### Options

```
      --context int        pinned context tier in tokens; llamacpp defaults to the server's n_ctx
      --endpoint string    runtime endpoint URL the member is reached at (default "http://127.0.0.1:11434")
      --floor float        minimum tokens per second per session; default 20
  -h, --help               help for create
      --id string          member id; default is the node
      --json               emit the result as JSON
      --model string       model name as the runtime lists it; default is the single model matching the pool name
      --port int           runtime port on the node (default: try 11434, 12434, 12500, 8080)
      --runtime string     member runtime: ollama or llamacpp (default "ollama")
      --slots int          concurrent sessions the member takes; default is measured by calibration
      --transport string   how obey reaches the member: ssh-tunnel (default for a remote node) or direct
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey pools](../obey_pools/)	 - Run one model on several machines and manage the pool
