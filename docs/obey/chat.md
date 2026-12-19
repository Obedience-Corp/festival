---
title: "Chat with Obey"
description: "Use obey chat to talk to any configured model, switch between conversations, approve tool calls, and recover interrupted replies."
weight: 4
---

# Chat with Obey

`obey chat` is a terminal workspace for conversations with any provider the
daemon has configured. The daemon owns each conversation, so it keeps going when
you close the window.

Run it inside a camp:

```sh
obey chat
obey chat @builder
```

The first form opens your last conversation in this camp, or an empty New chat.
The second opens one named session. Opening chat doesn't create a session; your
first message does.

## Find your way around

| Key | Action |
| --- | --- |
| **Ctrl+P** | Search every command. Typing `/` in an empty message box does the same. |
| **F1** | Show shortcuts and connection details. |
| **F2** | Open Sessions. **Tab** includes ended conversations. |
| **F3** | Start a new chat. Your draft stays with the old one. |
| **F4** | Choose the provider, model, and settings. |
| **Ctrl+T** | Switch between the chat and its activity. |
| **Ctrl+Y** / **Ctrl+N** | Approve or deny the tool call on screen. |
| **Esc** | Stop the current reply. The session stays open. |
| **Ctrl+C** twice | Leave chat. |

**Enter** sends, and **Alt+Enter** adds a line. Pasting several lines never
sends them. **Ctrl+O** attaches an image.

## Keep a long conversation going

- `/compact` summarizes the conversation and continues from the summary, so the
  next message sends less. Your transcript stays complete and readable.
- `/clear` starts a new chat with the same provider and model. The old one stays
  in Sessions.

## Continue after an interruption

If the daemon restarts, running conversations appear as **paused** in Sessions.
Open one, type, and press **Enter** to continue it.

If a reply was cut off, chat shows the message, why it stopped, and how many tool
calls had started. You can drop the reply and keep what was written, or retry.
Retry asks you to confirm when a tool may already have run, because it could run
twice.

If the daemon never received your message, press **Enter** to send it again. Obey
recognizes a late first copy, so the message runs once.

## Sessions you started elsewhere

Agents you started in another terminal also appear in Sessions. You can always
read them. You can send to one only while it has a working input channel;
otherwise chat shows **View only**. See
[everyday use]({{< ref "/obey/usage" >}}) for how tracking works.
