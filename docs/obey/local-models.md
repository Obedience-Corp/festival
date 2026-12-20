---
title: "Use a local model server with Obey"
description: "Connect Obey to a llama.cpp server you run yourself, with a worked example for Qwen4-35B-A3B on a 16 GB GPU."
weight: 5
---

# Use a local model server with Obey

In Obey, a **provider** is a named connection profile in `~/.obey/daemon.yaml`,
not necessarily a company or hosted service. You choose the name. A profile with
`type: openai` can point at any server on your machine that speaks the
OpenAI-style API, such as llama.cpp's `llama-server`. Despite the type name,
requests go to the address in `base_url`, not to OpenAI.

Use this when Obey's built-in local runtimes cannot run the model you want. The
trade-off is that you manage the server yourself:

- You start and stop it. Obey does not.
- Obey does not budget GPU memory for it, so other GPU programs can collide
  with it.

## Example: Qwen4-35B-A3B on a 16 GB GPU

This was tested with Obey 0.11.0, llama.cpp build `b13043`, Linux, an NVIDIA
RTX 5060 Ti (16 GB), and 64 GB of system RAM. Other hardware may need different
settings.

The model files are the
[GSQ-RCO GGUF builds](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF)
from ISTA-DASLab. This example uses `IQ3_XXS`.

### 1. Build a llama.cpp that supports Qwen4

Qwen4 support was merged in
[llama.cpp #33626](https://github.com/ggml-org/llama.cpp/pull/33626). Older
builds, including some distribution packages, fail to load the model with
`unknown pre-tokenizer type: 'qwen4'`.

You need Git, CMake, a C++ compiler, and the CUDA toolkit.

```sh
git clone --depth 1 --branch b13043 https://github.com/ggml-org/llama.cpp ~/llama.cpp
cd ~/llama.cpp
cmake -B build -DGGML_CUDA=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build -j --target llama-server
```

### 2. Download the model

This downloads about 37 GB. It needs the
[Hugging Face CLI](https://huggingface.co/docs/huggingface_hub/guides/cli).

```sh
mkdir -p ~/models/qwen4
cd ~/models/qwen4
hf download ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF \
  Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf \
  ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf \
  --local-dir .
mv ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf \
  Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00002-of-00002.gguf
```

The second file is a lookup table that stays in system memory. The rename lets
llama.cpp find it as the second half of the model. The model card also offers a
larger BF16 table, which its benchmarks used.

### 3. Start the server

```sh
cd ~/models/qwen4
~/llama.cpp/build/bin/llama-server \
  -m Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf \
  --alias Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS \
  --host 127.0.0.1 --port 12500 \
  -ngl 99 --n-cpu-moe 20 -c 131072 -np 1 -fa on --jinja \
  --cache-type-k q8_0 --cache-type-v q8_0 --cache-ram 0 \
  --load-mode mmap --lazy-mode on -b 2048 -ub 1024 \
  --sse-ping-interval -1
```

Keep `--sse-ping-interval -1`. By default `llama-server` sends a keep-alive ping
after 30 quiet seconds, which Obey 0.11.0 cannot read. Long prompts then fail with
`provider error 7004: OpenAI request failed`.

Leave it running. In another terminal, `curl http://127.0.0.1:12500/health`
returns `{"status":"ok"}` once the model has loaded.

On the test machine, GPU memory use was about 14 to 15 GB including the desktop.
Generation ran at roughly 27 to 38 tokens per second.

If the server runs out of GPU memory, close other GPU programs, raise
`--n-cpu-moe` to keep more of the model in system memory, or lower the context
size with `-c`.

### 4. Add the provider

Add this profile to `~/.obey/daemon.yaml`. If the file already has a
`providers:` section, put `qwen4-local` inside it instead of adding a second
`providers:` key.

```yaml
providers:
  qwen4-local:
    type: openai
    enabled: true
    base_url: http://127.0.0.1:12500/v1
    api_key: local-no-auth
    default_model: Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS
```

`local-no-auth` is a placeholder, not a secret. This server does not check it,
but Obey needs a value to list the models. For real credentials, follow
[Provider profiles and credentials]({{< ref "/obey/configuration" >}}).

Restart the daemon. A restart interrupts active daemon-owned work.

```sh
obey service restart
```

### 5. Use it

```sh
obey run -p qwen4-local -m Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS "Summarize this project."
```

In `obey chat`, press **F4**, press **Shift+Tab** to move to the provider field,
choose `qwen4-local`, then press **Tab** and choose the model. The model list
shows one provider's models at a time.

If you have more than one machine that can run this model, put them in a
[model pool]({{< ref "/obey/model-pools" >}}) and Obey shares the work between them.

## Why not the llamacpp provider type?

Obey also has a `llamacpp` provider type that starts the server and manages GPU
memory for you. In Obey 0.11.0 it rejects this setup with
`does not fit at any context tier on any node`. It counts both model files
against GPU memory, although the lookup table and part of the model stay in
system memory. Use the `type: openai` profile above for this model.
