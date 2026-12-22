---
title: "Obey Voice Python SDK"
description: "Build a voice agent in Python with Obey Voice: install the SDK, give the agent your own functions as tools, use your own model, stream speech, and handle errors."
weight: 10
---

# Obey Voice Python SDK

Build an agent people can talk to. You write the instructions and the Python
functions it can call. [Obey Voice](https://github.com/Obedience-Corp/obey-voice)
does the listening and the talking.

This SDK is separate from the other Obey SDKs. It runs the `obey-voice` program
and doesn't need the Obey daemon.

## Install

```sh
brew install obedience-corp/tap/obey-voice
pip install obey-voice-sdk
```

The package is imported as `obey_voice`.

## Requirements

- Python 3.11 or later, on macOS or Linux.
- Obey Voice 0.7.0 or later on your `PATH`. The SDK refuses an older version.
- [Ollama](https://ollama.com) with a model that supports tool calls, unless you
  [use your own model](#use-your-own-model). We recommend `qwen4`, a 37 GB
  download that uses about 25 GB of memory: `ollama pull qwen4`.

The first session downloads the speech models if they aren't on the machine yet,
so it takes longer to open.

## Quick start

```python
import asyncio

from obey_voice import Agent


def check_stock(item: str) -> str:
    """Look up how many of an item are in stock."""
    return f"4 of {item}"


agent = Agent(
    "Robin",
    "You run the stock room of a small cafe. Be brief.",
    model="qwen4",
    tools=[check_stock],
)


async def main() -> None:
    async with agent.session() as session:
        reply = await session.ask("Do we have oat milk?")
        print(reply.text)
        if reply.audio is not None:
            reply.audio.save_wav("reply.wav")


asyncio.run(main())
```

This prints the answer and saves the spoken version to `reply.wav`. Without
asyncio, use `with agent.sync_session() as session:` and call `session.ask`
directly.

Smaller models, such as `qwen3:8b`, need less memory but sometimes answer
without calling a tool. `reply.tools` lists the calls that were made.

Keep one session open for a whole conversation. Each session loads its own
speech models, so opening one per question is slow.

## What you can do

| Task | How |
| --- | --- |
| Ask in text | `session.ask(text)` |
| Ask with speech | `session.listen(audio)`, with 16 kHz mono 16-bit audio |
| Use a live microphone | Pass `session.listen` an async iterable of audio bytes |
| Follow a reply as it happens | Iterate the turn for text, tool calls, and audio |
| Stop a reply | `await turn.interrupt()` |
| Speak exact text, such as a greeting | `session.synthesize(text)` |
| Choose a voice | `voice=` on `Agent`. List voices with `obey-voice voices` |

The SDK has no microphone or speaker code of its own. The
[microphone example](https://github.com/Obedience-Corp/obey-voice-python-sdk/blob/main/examples/microphone.py)
shows a complete spoken conversation.

## Give the agent tools

A tool is a Python function with type hints and a docstring. The model sees its
name, docstring, and types. Your function runs in your own process.

**A tool runs without asking anyone.** The request comes from whoever is talking
to the agent, so check the arguments as you would any user input. Raise
`ToolError` to tell the model what was wrong.

The agent only gets the tools you list. It can't use Obey Voice's own shell,
file, or web tools.

## Use your own model

Pass `respond` instead of `model` to call any model or API. Each sentence is
spoken as soon as it is complete.

```python
from collections.abc import AsyncIterator

from obey_voice import Agent, Message


async def respond(messages: list[Message]) -> AsyncIterator[str]:
    question = messages[-1].content
    yield f"You asked: {question}"


agent = Agent("Robin", "Be brief.", respond=respond)

with agent.sync_session() as session:
    print(session.ask("Is anyone there?").text)
```

`tools=` only works with `model=`. With `respond`, call your tools inside the
function.

## What stays on your machine

Speech recognition and speech run on your machine. With a local Ollama model,
the conversation stays there too. With `respond`, it goes wherever your function
sends it.

Each session starts its own private Obey Voice process, which only your machine
can reach. It doesn't read or change your Obey Voice settings or conversations.

## Handle errors

Every error derives from `ObeyVoiceError`.

| Error | Meaning |
| --- | --- |
| `EngineNotFound` | `obey-voice` is not on your `PATH`. |
| `UnsupportedEngine` | Obey Voice is too old for this SDK. |
| `LaunchError` | Obey Voice refused the settings or stopped early. |
| `SessionClosed` | The session ended. A turn in progress is not retried. |
| `TurnFailed` | The turn ended without an answer. |
| `ProtocolError` | Obey Voice sent something the SDK could not read. |

## Source and guide

- [Source on GitHub](https://github.com/Obedience-Corp/obey-voice-python-sdk)
- [Package on PyPI](https://pypi.org/project/obey-voice-sdk/)
- [Guide](https://github.com/Obedience-Corp/obey-voice-python-sdk/blob/main/docs/guide.md)
- [Examples](https://github.com/Obedience-Corp/obey-voice-python-sdk/tree/main/examples)

The SDK is open source under Apache-2.0. Obey Voice is AGPL-3.0, and the SDK
runs it as a separate program.
