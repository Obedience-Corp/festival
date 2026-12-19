---
title: "obey bridge install"
linkTitle: "obey bridge install"
description: "Install obey's bridge hook for a provider"
---

## obey bridge install

Install obey's bridge hook for a provider

### Synopsis

Install obey's bridge hook for one provider, or for every provider with 'all'.

With 'all --scope user', providers whose tool is not installed on this machine are skipped so no config files or directories are created for tools you do not use. Naming a provider installs its hook regardless. Re-run after installing another tool.

```
obey bridge install <provider|all> [flags]
```

### Options

```
  -h, --help                 help for install
      --print                print the merged config without writing it
      --scope string         install scope: campaign or user (default "campaign")
      --use-current-binary   write this installation's path instead of the installer's obey or the running daemon's binary
```

### Options inherited from parent commands

```
      --debug           print bridge hook diagnostics instead of staying silent
      --no-color        disable colored output
      --socket string   override resolved socket path (default: from config or ~/.local/share/obey/daemon.sock)
      --theme string    color theme: adaptive, light, dark, high-contrast (default "adaptive")
```

### SEE ALSO

* [obey bridge](../obey_bridge/)	 - Bridge external terminal sessions into obey
