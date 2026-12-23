---
title: "festival install"
linkTitle: "festival install"
description: "Install the festival suite (camp, fest, and festival)"
---

## festival install

Install the festival suite (camp, fest, and festival)

### Synopsis

install installs the festival suite (camp, fest, and festival).

The target is required. festival, camp, and fest all install the suite bundle;
camp and fest are not published independently, so passing either one still installs
the whole suite and prints a notice saying so.

obey installs the obey daemon and the ob developer CLI as their own package.

obey-voice installs the Obey Voice terminal app and its speech libraries. --with homebrew or
--with scoop has that package manager install it instead. An Obey Voice from Homebrew or Scoop
stays theirs: festival update and uninstall run the package manager's own commands. --force adds
a Festival-managed copy beside it.

A namespace/camp-* or namespace/fest-* target selects that exact marketplace plugin.

--no-restart applies to obey only. Installing over a running daemon restarts it so the
supervised process is the version that was just placed, which marks every live session
failed; --no-restart installs the binaries, leaves the daemon alone, and reports the
restart as pending. The flag is accepted and ignored for festival, camp, and fest.

app installs Festival App, the desktop app, the standard way for this system: the app bundle in /Applications (or ~/Applications) on macOS, the App's own installer on Windows, the deb through apt on Debian and Ubuntu, and the AppImage in ~/.local/bin elsewhere. Every download is checked against the signed marketplace and the App's own update signature before anything is placed. --format appimage or --format deb chooses the Linux format. Quit Festival App before installing over it.

```
festival install <festival|camp|fest|obey|obey-voice|app|namespace/camp-plugin|namespace/fest-plugin> [flags]
```

### Options

```
      --allow-unverified   allow installing unsigned content without prompting
      --channel string     release channel (stable|rc|dev) (default "stable")
      --force              install a hub copy even when another installer already provides the package
      --format string      Linux only: install Festival App as appimage or deb
  -h, --help               help for install
      --json               emit JSON output
      --no-restart         install the new obey binaries without restarting the running daemon
      --no-shell-setup     disable automatic terminal integration (remembered across updates)
      --with string        obey-voice only: install with homebrew or scoop
```

### Options inherited from parent commands

```
      --managed   use a separate Festival-managed toolchain without modifying package-owned files
```

### SEE ALSO

* [festival](../festival/)	 - Festival hub: install, onboard, and launch camp/fest tools
