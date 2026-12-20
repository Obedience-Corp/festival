---
title: "obey pools add"
linkTitle: "obey pools add"
description: "Add a member to a pool"
---

## obey pools add

Add a member to a pool

### Synopsis

Add a member to a pool. <node> is local or a machine id from
~/.obey/machines.yaml.

Without --endpoint, obey looks for runtimes on the node (ports 11434, 12434,
12500 and 8080, or --port) through one temporary ssh tunnel, and picks the
model whose family or name contains the pool name. Several matches prompt
once on a terminal; --model picks one without a prompt. The member is reached
through an ssh tunnel, so the host must accept non-interactive ssh.

With --endpoint and --transport direct, obey reaches the runtime at that URL.

```
obey pools add <name> <node> [flags]
```

### Options

```
      --context int        pinned context tier in tokens; llamacpp defaults to the server's n_ctx
      --endpoint string    runtime endpoint URL the member is reached at
  -h, --help               help for add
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
