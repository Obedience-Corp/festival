---
title: "fest workflow approve"
linkTitle: "fest workflow approve"
description: "Approve a blocking checkpoint"
---

## fest workflow approve

Approve a blocking checkpoint

### Synopsis

Approve a blocking checkpoint and proceed to the next step.

Some workflow steps require explicit user approval before proceeding.
This is typically used for review gates or major decision points.

After approval:
  - The current step is marked as approved
  - The workflow advances to the next step

Auto approval:
  Configuring hooks.definitions.approval_judge is the operator opt-in that
  delegates blocking checkpoints away from human review. With that hook set,
```bash
  fest next auto-invokes the judge on blocking WORKFLOW.md / GATES.md steps.

  Use 'fest workflow judge' to re-run the judge explicitly after a rejection;
  '--auto' remains a backwards-compatible alias. Agents must not clear checkpoints with --as agent;
  agent-actor decisions are recorded only via the judge path.

  Checkpoint classes:
    artifact_review         : deliverables can be auto-judged when evidence is ready
    operator_attestation    : human must approve; --auto is refused and plain
                              manual approval requires an interactive TTY

  approvals.mode changes who decides. Set it in .festival/config.yaml for the
  workspace or in fest.yaml for one festival; fest.yaml wins.
    judge (default)         : as described above
    auto                    : the configured judge also decides
                              operator_attestation checkpoints
    human                   : a person decides every blocking checkpoint
  Steps marked approval: human-required need a person in every mode.

  Presentation-like steps require non-empty evidence (e.g. output_specs/PRESENTATION.md)
  before the judge is invoked. Missing evidence blocks deterministically without a model call.

  After a judge reject, re-submit with: fest workflow judge
  Operator override: run --override-judge --summary "..." from a real terminal
  and type APPROVE when prompted; records decision_actor=user_override.

  When an approval judge is configured, non-interactive manual approve is
  refused, including --override-judge and --judge-command, so agents cannot
  mint decision_actor=user or user_override. Use a real terminal and type
  APPROVE.

  The judge command receives JSON on stdin using schema fest.approval.judge/v1
  and must return JSON on stdout with decision "approve" or "reject" and a
  reason. Missing commands, timeouts, non-zero exits, malformed JSON, unknown
  decisions, and empty reasons fail closed and do not approve the checkpoint.

  The request's phase_tasks field lists the phase's task counts and every
  blocked task with its reason and deferral, so a gate is never judged blind
  to blocked work. A GATES.md step is refused while any task in the phase is
  blocked without a deferral.

  The judge command is resolved as: --judge-command flag, else the
  hooks.definitions.approval_judge hook in .festival/config.yaml. If neither is
  set, --auto fails closed and leaves the checkpoint unchanged.

  To choose and test a judge step by step, run 'fest hooks judge' in a terminal.
  By hand: install the reference judge, then declare it in festivals/.festival/config.yaml
  (swap claude for grok, codex, or fx):

      go install github.com/Obedience-Corp/judge-agent/cmd/judge-agent@latest

      hooks:
        definitions:
          approval_judge:
            command: judge-agent --agent claude

  By default --auto launches the judge in the background and returns
  immediately; the checkpoint stays blocked until the verdict lands, and
  'fest show' renders the waiting-on-judge state while it runs. Use --wait
  to block until the judge returns instead.
```

Standalone workflows:
  A WORKFLOW.md outside a festival has no approval judge to delegate to, so
  its blocking checkpoints are always a human decision. Approving one requires
  an interactive terminal and typing APPROVE; --auto, --judge-command and
  --override-judge do not apply there.

Pinning:
  --expect-step N refuses the approval, changing nothing, unless the
  checkpoint is at step N. A tool that shows the user one checkpoint and then
  runs this command passes the step it showed, so a workflow that has moved on
  is not approved at a different step.

```
fest workflow approve [flags]
```

### Options

```
      --auto                     delegate this checkpoint decision to the configured approval judge command
      --expect-step int          refuse unless the checkpoint is at this step number
  -h, --help                     help for approve
      --judge-command string     approval judge command for --auto (overrides the .festival/config.yaml hooks.definitions.approval_judge hook; requires an interactive TTY)
      --judge-timeout duration   maximum time to wait for the approval judge (0 waits until it returns)
      --override-judge           operator override of a judge/readiness reject (requires --summary and an interactive TTY)
      --summary string           approval summary or rationale (required with --override-judge)
      --wait                     block until the judge returns instead of launching it in the background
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
