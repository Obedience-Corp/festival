---
title: "Use every machine you have"
description: "Pair the Obey daemons on your machines to see what each one is doing, add idle machines to busy pools, and share capacity fairly."
weight: 7
---

# Use every machine you have

When several of your machines run Obey, you can pair them. This one then shows
what each of the others has loaded, how busy it is, and how much it has been used.

Pairing only shares that report. A paired machine's sessions and files stay out
of reach, and pairing doesn't let one machine run sessions on another.

## Pair a machine

Obey must be installed and running on both machines, and the other machine must be
in your [`camp machine`]({{< ref "/cli-reference/camp/camp_machine" >}}) list.

```sh
obey machines pair studio
```

1. Obey shows the other machine's fingerprint. Compare it with the one on that
   machine, then answer `y`.
2. If both machines use the same Tailscale account, and you reach the other one
   at its Tailscale address, pairing finishes here.
3. Otherwise Obey shows a request ID and a code. On the other machine, run
   `obey devices approve REQUEST_ID` and enter the code.

To approve every request by hand, set `tailscale_identity: "off"` under `network:`
in the other machine's `~/.obey/daemon.yaml`, then restart its daemon.

Pairing works in one direction. Pair from the other side too if you want both
machines to see each other.

To end a pairing, run `obey machines unpair studio` here and
`obey devices revoke DEVICE_ID` on the other machine
(`obey devices list` shows the ID).

## See what your machines are doing

```sh
obey machines status
obey usage rollup --fleet --by machine,model
```

The first command shows each machine's model servers, loaded models, and memory.
The second shows tokens and cost for the last 24 hours across machines. Without
`--fleet`, `obey usage rollup` covers this machine only, and `--since 7d` looks
further back.

## Add an idle machine to a busy pool

When every slot in a [pool]({{< ref "/obey/model-pools" >}}) is busy and a paired
machine already has the pool's model, `obey doctor` shows the command that adds it.

To have Obey add it for you:

```sh
obey pools edit qwen4 --auto-add present
```

Obey does this only when the model is already **loaded** on the other machine. It
never downloads or loads a model there. The machine starts with one slot until you
calibrate it. `--auto-add off` goes back to suggestions only.

## Keep room for your own work

A machine can belong to several pools. To limit what they use together, add this to
`~/.obey/daemon.yaml` on the machine that runs your pools:

```yaml
fleet:
  machines:
    local:
      slots: 8
      reserve:
        slots: 2
    laptop:
      slots: 1
```

`local` is this machine, and other entries use the machine's ID. Here Obey runs at
most six replies at once on this machine, across every pool, and leaves two slots
for you. Restart the daemon to apply it: `obey service restart`.

You can also reserve `memory`, such as `8GiB`. Obey warns when the machine goes
past it but doesn't stop work.

## Choose how work spreads out

```sh
obey pools edit qwen4 --placement spread
```

`pack`, the default, fills your fastest machines first. `spread` prefers the least
busy one.

## Error codes

| Code | What happened | What to do |
| --- | --- | --- |
| 5071 | Every slot on the machine stayed busy until the wait ran out. | Try again, or raise `slots` or lower `reserve.slots` for that machine. |
| 5072 | No machine in the pool has enough context for this session. | Lower `--min-context`, add a machine with more context, or start a new session. |
| 6031 | Obey can't reach a paired machine. | Check that it is on and that `obey service status` there shows the daemon running. |
| 6032 | The machine's identity changed since you paired it. | If you reinstalled Obey there, unpair it and pair again. If not, find out why first. |
| 6033 | No paired machine has that ID. | Run `obey machines list`, or pair it. |
