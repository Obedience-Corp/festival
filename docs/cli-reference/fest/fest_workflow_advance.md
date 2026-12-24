---
title: "fest workflow advance"
linkTitle: "fest workflow advance"
description: "Complete current step and move to next"
---

## fest workflow advance

Complete current step and move to next

### Synopsis

Mark the current workflow step as complete and advance to the next step.

This command:
  1. Marks the current step as completed
  2. Advances the workflow to the next step
  3. Saves the updated state

If the current step has a blocking checkpoint, advance records that the work
is done and stops there, awaiting approval. Only 'fest workflow approve' moves
past a checkpoint. After you reject a step, advance re-submits the revision and
you decide again. After an approval judge rejects one, use 'fest workflow judge'.

```
fest workflow advance [flags]
```

### Options

```
  -h, --help   help for advance
```

### Options inherited from parent commands

```
      --config string   config file (default: ~/.obey/fest/config.json)
      --debug           enable debug logging
      --no-color        disable colored output
      --phase string    specify phase directory (e.g., 001_INGEST)
      --verbose         enable verbose output
```

### SEE ALSO

* [fest workflow](../fest_workflow/)	 - Manage workflow-based phase execution
