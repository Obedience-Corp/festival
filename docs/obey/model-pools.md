---
title: "Run one model on several machines"
description: "Create an Obey model pool so several machines share one model's work, then calibrate, watch, and change it."
weight: 6
---

# Run one model on several machines

A **pool** is one provider name for the same model served by several machines.
You start sessions with the pool's name, and Obey picks a machine for each one.

Use a pool when you run more sessions at once than one machine can serve at a
speed you like. With one machine, use an ordinary provider.

## Before you start

- Each machine runs its own Ollama or llama.cpp server, with the model already
  there. Obey doesn't install, start, or configure those servers, and doesn't
  download models to them.
- Other machines must be in your machine list. Add them with
  [`camp machine`]({{< ref "/cli-reference/camp/camp_machine" >}}).
- Obey reaches other machines over SSH without a password prompt. Check with
  `ssh HOST true`. The model server can stay on that machine's loopback address.

Only the machine running Obey needs Obey installed.

## Create a pool

This pool is called `qwen4`. It starts with Ollama on this machine, then adds a
machine called `laptop`:

```sh
obey pools create qwen4 --model qwen4:latest --context 32768
obey pools add qwen4 laptop
obey pools status qwen4
```

`add` looks for a server on the other machine and picks the model whose name
matches the pool. If several match, it asks. Use `--runtime llamacpp` for
llama.cpp, and `--model` or `--port` when Obey can't tell which one you mean.

`--context` is the context size in tokens. It must match what the server
provides. llama.cpp reports its own, so you can leave it out there.

Every machine in a pool must serve the same model family. Different builds and
quantizations are fine.

## Use it

Give the pool's name as both provider and model:

```sh
obey run --provider qwen4 --model qwen4 "Summarize this project's structure"
```

In `obey chat`, press **F4** and choose the pool as the provider.

If a session needs a large context, say so when you create it. Obey then places
it only on a machine that has enough:

```sh
obey session create --provider qwen4 --model qwen4 --min-context 64k
```

`obey run` takes the same `--min-context`. With `--json`, each result names the
machine that served it, in `pool_member` and `node`.

## Watch and change it

```sh
obey pools
```

In a terminal, this opens a live view of each machine's state, slots, and speed.
Press **n** to create a pool, **a** to add a machine, **e** to edit one, **o** to
turn one off, **c** to calibrate, and **?** for every key.

The same changes from the command line:

```sh
obey pools edit qwen4 laptop --slots 2
obey pools edit qwen4 laptop --disable
obey pools remove qwen4 laptop
```

## Slots and calibration

A **slot** is one reply running at a time on a machine. When every slot on a
machine is busy, the next reply there waits, and the session says what it is
waiting for.

Obey measures each machine when you add it. It gives the machine as many slots
as it can serve while every session stays at 20 tokens per second or faster. To
change that target or measure again:

```sh
obey pools edit qwen4 --floor 15
obey pools calibrate qwen4 --when-idle
```

Calibrate again after you change the model, context, or server settings. Close
other GPU work first, because it slows the measurement.

If a server handles fewer requests at once than it could,
`obey runtime tune qwen4` shows which setting to change. It changes nothing itself.

## When a machine goes away

- A reply that never reached the machine is sent to another one.
- A reply that was already running fails once. The session's next reply runs on
  another machine with the same kind of server, or waits for its own to return.
- A session with history moves only between machines with the same kind of
  server: Ollama to Ollama, or llama.cpp to llama.cpp.

The first reply after a move is slower, because the new machine reads the whole
conversation again. To move an idle session yourself:

```sh
obey session move SESSION_ID --to laptop
```

## Check for problems

```sh
obey doctor
```

Doctor tests every machine in every pool: whether it answers, whether its
context matches, and whether its speed still matches its calibration. Most
problems come with the command that fixes them.

Next: [let Obey see your other machines]({{< ref "/obey/machines" >}}), so a busy
pool can suggest an idle one.
