---
title: "Obey Go SDK"
description: "Install the Obey Go SDK, run a prompt, keep a durable job across restarts, answer tool approvals, stream answers, and handle errors."
weight: 7
---

# Obey Go SDK

Run prompts, keep durable sessions, and follow agent work from a Go program.
Read the [SDK overview]({{< ref "/obey/sdks" >}}) first for the shared concepts.

## Install

```sh
go get github.com/Obedience-Corp/obey-go-sdk@latest
```

Import the package:

```go
import "github.com/Obedience-Corp/obey-go-sdk/pkg/obey"
```

## Requirements

- Go 1.24 or later. The SDK uses only the standard library at runtime.
- The `obey` CLI on your `PATH`, installed with `festival install obey`.
- A running Obey daemon with a camp, a provider, and a model configured. The
  SDK never starts or configures the daemon.
- Obey 0.12.0 or later for sessions, approvals, and observation. With older
  releases, `RunPrompt` and `StreamPrompt` work and the other methods return
  `unsupported_protocol`.
- Obey 0.13.0 or later for session timers.
- Obey 0.15.0 or later for pools, paired machines, usage totals, and
  `MinContext`.

## Quick start

Replace the camp, provider, and model with ones your daemon has configured.

```go
package main

import (
	"context"
	"fmt"
	"log"

	"github.com/Obedience-Corp/obey-go-sdk/pkg/obey"
)

func main() {
	if err := run(context.Background()); err != nil {
		log.Fatal(err)
	}
}

func run(ctx context.Context) error {
	client, err := obey.NewClientFromPath(obey.WithCamp("my-camp"))
	if err != nil {
		return err
	}
	defer client.Close()

	result, err := client.RunPrompt(ctx, "Summarize the current project", &obey.RunOptions{
		SessionOptions: obey.SessionOptions{
			Provider: "your-provider",
			Model:    "your-model",
		},
	})
	if err != nil {
		return err
	}

	fmt.Println(result.Text)
	return nil
}
```

Every daemon call takes a `context.Context`, so request contexts and your own
cancellation reach the CLI. `RunPrompt` creates its own session and stops it
when the answer arrives.

## What you can do

| Task | Method |
| --- | --- |
| Run one prompt | `Client.RunPrompt`, `Client.StreamPrompt` |
| Start or reopen a durable session | `Client.CreateSession`, `Client.OpenSession` |
| Send work and wait for the result | `Session.Send`, `Turn.Wait`, `Turn.State` |
| Recover a turn after a restart | `Client.OpenTurn`, or `Session.Send` again with the same `IdempotencyKey` |
| Answer tool approvals | `Session.PendingApprovals`, `Session.RespondApproval` |
| Watch activity | `Session.Attach`, `Client.Observe` |
| Read history | `Session.Transcript` |
| Manage timers the model set | `Session.Timers`, `Session.CancelTimer`, `EventTimerFired` events |
| Stop work | `Turn.Cancel`, `Session.Stop` |
| List providers and models | `Client.Providers`, `Client.Models`, `Client.RefreshModels`, `Client.Preflight` |
| Read pool health and free slots | `Client.Pools` |
| List paired machines and what they last reported | `Client.Machines`, `Client.MachineStatus` |
| Add up tokens and cost | `Client.UsageRollup` |
| Check whether a provider keeps what it is sent on this machine | `ProviderInfo.OnDevice` |
| Check the installed Obey | `Client.Capabilities`, `Client.RefreshCapabilities`, `Client.Status` |

`Client.Close` ends this client's `obey` child processes. It never stops a
session; only `Session.Stop` does.

## Run a durable job

This job survives a restart. It saves the prompt and an idempotency key to
`job.json` before sending, and saves the session as soon as it exists. Stop the
program at any point and run it again: the daemon returns the turn it already
accepted instead of running the prompt twice.

```go
package main

import (
	"context"
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"log"
	"os"

	"github.com/Obedience-Corp/obey-go-sdk/pkg/obey"
)

type job struct {
	Prompt  string           `json:"prompt"`
	Key     string           `json:"key"`
	Session *obey.SessionRef `json:"session,omitempty"`
}

const statePath = "job.json"

func main() {
	if err := run(context.Background()); err != nil {
		log.Fatal(err)
	}
}

func run(ctx context.Context) error {
	j, err := load()
	if err != nil {
		return err
	}

	client, err := obey.NewClientFromPath(obey.WithCamp("my-camp"))
	if err != nil {
		return err
	}
	defer client.Close()

	var session *obey.Session
	if j.Session != nil {
		session, err = client.OpenSession(ctx, *j.Session)
	} else {
		session, err = client.CreateSession(ctx, &obey.SessionOptions{
			Provider: "your-provider",
			Model:    "your-model",
		})
		if session != nil {
			ref := session.Ref()
			j.Session = &ref
			if saveErr := save(j); saveErr != nil {
				return saveErr
			}
		}
	}
	if err != nil {
		return err
	}

	turn, err := session.Send(ctx, j.Prompt, &obey.SendOptions{IdempotencyKey: j.Key})
	if err != nil {
		return err
	}
	result, err := turn.Wait(ctx)
	if err != nil {
		return err
	}
	fmt.Println(result.Text)
	return nil
}

func load() (*job, error) {
	data, err := os.ReadFile(statePath)
	if errors.Is(err, fs.ErrNotExist) {
		key := make([]byte, 16)
		if _, err := rand.Read(key); err != nil {
			return nil, err
		}
		j := &job{Prompt: "Draft release notes for the last ten commits", Key: hex.EncodeToString(key)}
		return j, save(j)
	}
	if err != nil {
		return nil, err
	}
	var j job
	return &j, json.Unmarshal(data, &j)
}

func save(j *job) error {
	data, err := json.Marshal(j)
	if err != nil {
		return err
	}
	return os.WriteFile(statePath, data, 0o600)
}
```

`CreateSession` can return a session together with an error, because the
session may exist even when a later step failed. Save the reference whenever
you get one. The SDK never retries a create or a send for you.

## Answer tool approvals

In `supervised` mode, each gated tool call waits for your decision. This
program approves calls to two tools and denies the rest while the turn runs.

```go
package main

import (
	"context"
	"fmt"
	"log"
	"time"

	"github.com/Obedience-Corp/obey-go-sdk/pkg/obey"
)

var allowed = map[string]bool{"read_file": true, "list_files": true}

func main() {
	if err := run(context.Background()); err != nil {
		log.Fatal(err)
	}
}

func run(ctx context.Context) error {
	client, err := obey.NewClientFromPath(obey.WithCamp("my-camp"))
	if err != nil {
		return err
	}
	defer client.Close()

	session, err := client.CreateSession(ctx, &obey.SessionOptions{
		Provider: "your-provider",
		Model:    "your-model",
		Mode:     "supervised",
	})
	if err != nil {
		return err
	}
	defer session.Stop(ctx)

	turn, err := session.Send(ctx, "List the files in this camp and summarize them", nil)
	if err != nil {
		return err
	}

	type outcome struct {
		result *obey.Result
		err    error
	}
	done := make(chan outcome, 1)
	go func() {
		result, err := turn.Wait(ctx)
		done <- outcome{result, err}
	}()

	for {
		select {
		case out := <-done:
			if out.err != nil {
				return out.err
			}
			fmt.Println(out.result.Text)
			return nil
		case <-time.After(time.Second):
		}
		pending, err := session.PendingApprovals(ctx)
		if err != nil {
			return err
		}
		for _, approval := range pending {
			approve := allowed[approval.ToolName]
			reason := ""
			if !approve {
				reason = "not on the allow list"
			}
			fmt.Println(approval.ToolName, approve)
			if err := session.RespondApproval(ctx, obey.ApprovalDecision{
				CallID:  approval.CallID,
				Approve: approve,
				Reason:  reason,
			}); err != nil {
				return err
			}
		}
	}
}
```

A real program might ask a person instead of using a fixed list.

## Stream a response

`StreamPrompt` returns events as they arrive.

```go
package main

import (
	"context"
	"fmt"
	"log"

	"github.com/Obedience-Corp/obey-go-sdk/pkg/obey"
)

func main() {
	if err := run(context.Background()); err != nil {
		log.Fatal(err)
	}
}

func run(ctx context.Context) error {
	client, err := obey.NewClientFromPath(obey.WithCamp("my-camp"))
	if err != nil {
		return err
	}
	defer client.Close()

	stream, err := client.StreamPrompt(ctx, "Explain how this project is built", &obey.RunOptions{
		SessionOptions: obey.SessionOptions{Provider: "your-provider", Model: "your-model"},
	})
	if err != nil {
		return err
	}
	defer stream.Close()

	for stream.Next() {
		if event := stream.Event(); event.Delta != nil {
			fmt.Print(event.Delta.Text)
		}
	}
	result, err := stream.Result()
	if err != nil {
		return err
	}
	fmt.Printf("\nfidelity=%s session=%s\n", stream.Fidelity(), result.Session.SessionID)
	return nil
}
```

Some providers only return the final answer. Then the stream has no deltas and
`stream.Fidelity()` reports final-only output. Set `RequireLiveEvents` in
`RunOptions` to fail before creating anything when live events are not
available.

## Run on a model pool

A [model pool]({{< ref "/obey/model-pools" >}}) spreads work over the machines in it.
To run on one, pass the pool's name as both the provider and the model.

```go
package main

import (
	"context"
	"fmt"
	"log"

	"github.com/Obedience-Corp/obey-go-sdk/pkg/obey"
)

func main() {
	if err := run(context.Background()); err != nil {
		log.Fatal(err)
	}
}

func run(ctx context.Context) error {
	client, err := obey.NewClientFromPath(obey.WithCamp("my-camp"))
	if err != nil {
		return err
	}
	defer client.Close()

	const pool = "team-pool"
	status, err := client.Pools(ctx, pool)
	if err != nil {
		return err
	}
	for _, p := range status.Pools {
		for _, m := range p.Members {
			fmt.Printf("%s: %s, %d slots free\n", m.ID, m.Health, m.AvailableSlots)
		}
	}

	result, err := client.RunPrompt(ctx, "Summarize the current project", &obey.RunOptions{
		SessionOptions: obey.SessionOptions{Provider: pool, Model: pool, MinContext: 16384},
	})
	if err != nil {
		return err
	}
	fmt.Println(result.Text)
	fmt.Println("served by", result.PoolMember, "on", result.Node)

	usage, err := client.UsageRollup(ctx, obey.UsageRollupRequest{Since: "24h", By: []string{"machine"}})
	if err != nil {
		return err
	}
	for _, row := range usage.Rows {
		fmt.Println(row.Machine, row.TokensInput, row.TokensOutput)
	}
	return nil
}
```

`MinContext` is the smallest context window, in tokens, the session needs. A pool
session is placed only on members that have it. If none do, the call fails
before a session is created.

`Result.PoolMember` and `Result.Node` name the pool member and machine
that served the turn. `Turn.Wait` sets them for every turn that ran on a pool.
`RunPrompt` and `StreamPrompt` set them only when you name a camp,
on the client or in `SessionOptions`. They are empty for hosted providers.

Usage can be grouped by model, provider, machine, pool member, or agent. If a
paired machine could not be read, it is listed in `usage.Unavailable`.

## Handle errors

Every SDK failure is an `*obey.Error`. Its `Code` is a stable string, and it
carries the `Session`, `TurnID`, and `IdempotencyKey` you need to recover.

```go
package main

import (
	"context"
	"errors"
	"fmt"
	"log"
	"time"

	"github.com/Obedience-Corp/obey-go-sdk/pkg/obey"
)

func main() {
	if err := run(context.Background()); err != nil {
		log.Fatal(err)
	}
}

func run(ctx context.Context) error {
	client, err := obey.NewClientFromPath(obey.WithCamp("my-camp"))
	if err != nil {
		return err
	}
	defer client.Close()

	ctx, cancel := context.WithTimeout(ctx, time.Minute)
	defer cancel()

	result, err := client.RunPrompt(ctx, "Say hello", &obey.RunOptions{
		SessionOptions: obey.SessionOptions{Provider: "your-provider", Model: "your-model"},
	})
	var obeyErr *obey.Error
	if errors.As(err, &obeyErr) && obeyErr.Code == "timeout" {
		return errors.New("no answer within a minute")
	}
	if err != nil {
		return err
	}
	fmt.Println(result.Text)
	return nil
}
```

A send that may or may not have reached the daemon fails with
`indeterminate_acceptance`. Resend it with the same key. If the installed Obey
cannot do what you asked, the call fails with `unsupported_protocol` or
`unsupported_capability` before anything is created.

## Platform support

| Platform | Status |
| --- | --- |
| Linux amd64 and arm64 | Tested against the daemon installed by Festival |
| macOS arm64 | The SDK's process handling is tested natively; the daemon integration is tested on Linux |
| Windows | Unsupported |

## Source and API reference

- [API reference on pkg.go.dev](https://pkg.go.dev/github.com/Obedience-Corp/obey-go-sdk/pkg/obey)
- [Source on GitHub](https://github.com/Obedience-Corp/obey-go-sdk)
- [Examples](https://github.com/Obedience-Corp/obey-go-sdk/tree/main/examples)
- [Sessions and recovery](https://github.com/Obedience-Corp/obey-go-sdk/blob/main/docs/lifecycle.md)
- [Compatibility](https://github.com/Obedience-Corp/obey-go-sdk/blob/main/docs/compatibility.md)
- [Release notes](https://github.com/Obedience-Corp/obey-go-sdk/blob/main/docs/release-notes.md)
