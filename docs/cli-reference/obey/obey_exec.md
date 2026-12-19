---
title: "obey exec"
linkTitle: "obey exec"
description: "Execute a command through the daemon"
---

## obey exec

Execute a command through the daemon

### Synopsis

Execute a command through the daemon in a camp context.

This allows running CLI tools (fest, camp, just, git) through the daemon,
which handles working directory resolution and command validation.

Every execution is camp-scoped for security. If --campaign is omitted, the
camp is inferred from the current working directory. --workdir is an optional
override that must resolve inside the camp boundary; it does not select the
camp on its own.

Only allowlisted commands run. The daemon ships a default allowlist (fest, camp,
just, git, and similar tooling). A camp can extend or replace it via
.campaign/settings/allowlist.json. A denied command fails with "command not
allowed".

Output is held until completion unless --follow is set. Stdout/stderr and the
child's exit status are preserved. --timeout 0 adds no command deadline;
positive timeouts must be 1-300 seconds. Ctrl+C cancels the remote command.

The command must be prefixed with -- to separate it from exec flags.

```
obey exec [flags] -- <command> [args...]
```

### Examples

```
  # Execute in the current camp (inferred from the working directory)
  obey exec -- fest status

  # Execute in a named camp
  obey exec --campaign obey-platform -- fest status

  # Execute just build with streaming output
  obey exec --campaign obey-platform --follow -- just build

  # Execute in a sub-directory of the camp (--workdir must be inside it)
  obey exec --campaign obey-platform --workdir path/to/project -- fest next
```

### Options

```
  -c, --campaign string   camp name or ID
  -f, --follow            stream output (default: wait for completion)
  -h, --help              help for exec
  -t, --timeout int       timeout in seconds (0 = no timeout; maximum positive value: 300)
  -w, --workdir string    working directory (overrides camp path)
```

### Options inherited from parent commands

```
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey](../obey/)	 - CLI for managing your agentic organization
