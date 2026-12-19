---
title: "obey usage rollup"
linkTitle: "obey usage rollup"
description: "Roll up tokens and cost by model, provider, machine, member or agent"
---

## obey usage rollup

Roll up tokens and cost by model, provider, machine, member or agent

### Synopsis

Sum tokens and cost over every recorded attempt in a time window, across
harness providers and local runtimes, grouped by the columns you choose.

Cost is shown in USD; a leading ~ means at least one attempt had only a partial
cost, so the figure is a floor. The machine column is the node that served the
attempt: "local" for this machine's runtimes, "-" for harness providers, and
"unknown" for pool attempts recorded before machines were tracked.

```
obey usage rollup [flags]
```

### Examples

```
  # Last 24 hours by model and provider
  obey usage rollup

  # Last week by machine and model, as JSON
  obey usage rollup --since 7d --by machine,model --json
```

### Options

```
      --by string         comma list of columns to group by: model, provider, machine, member, agent (default "model,provider")
  -c, --campaign string   restrict to one campaign (name or UUID)
      --fleet             add the usage paired machines report, labeled by machine (last 24h)
  -h, --help              help for rollup
      --json              output the rollup as JSON
      --since string      window start: a duration ago (24h, 7d) or an RFC 3339 time (default 24h)
      --until string      window end: a duration ago or an RFC 3339 time (default now)
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey usage](../obey_usage/)	 - View per-agent resource usage
