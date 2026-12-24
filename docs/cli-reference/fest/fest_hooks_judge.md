---
title: "fest hooks judge"
linkTitle: "fest hooks judge"
description: "Set up an approval judge"
---

## fest hooks judge

Set up an approval judge

### Synopsis

Set up an approval judge: a second AI that checks finished work, so your agent
waits for you less often. You still approve decisions, such as the plan.

This asks which judge to use, tries it on a small example, and saves it to
festivals/.festival/config.yaml for every festival in the camp. The judge can be
a local model through Obey, or an agent you already pay for.

A person runs this in a terminal. Agents cannot choose their own judge.

```
fest hooks judge [flags]
```

### Examples

```
  fest hooks judge
```

### Options

```
  -h, --help   help for judge
```

### Options inherited from parent commands

```
      --config string   config file (default: ~/.obey/fest/config.json)
      --debug           enable debug logging
      --no-color        disable colored output
      --verbose         enable verbose output
```

### SEE ALSO

* [fest hooks](../fest_hooks/)	 - Inspect lifecycle hooks and set up the approval judge
