# FOX Runtime on Nightjar OS

## What FOX does

FOX is a local AI inference gateway and command-line control plane. It sits between developer tools and one or more model-serving backends. The current source package describes adapters for:

- **llama.cpp / llama-server** for local GGUF inference.
- **vLLM** for a model-serving backend.
- **Ollama** for compatibility with an existing local model service.

FOX exposes two client-facing API styles:

- Ollama-compatible routes: `/api/tags` and streaming `/api/chat` (NDJSON).
- OpenAI-compatible routes: `/v1/models` and streaming `/v1/chat/completions` (SSE).

It also includes a CLI with `fox serve`, `fox ps`, `fox pull-alias`, and `fox run`. Model aliases and backend routing are configured through the registry/config files included in the archive.

## Why it belongs on Nightjar

Nightjar is the local Linux workstation. FOX provides a common gateway for local model backends, so compatible tools can use one endpoint while the operator changes which inference backend serves a model alias. The gateway can reduce app-specific backend wiring and make it easier to run local inference without sending prompts to a hosted model provider, provided the selected backend and client are actually configured locally.

FOX is complementary to Pulse and Syntax:

- **FOX** routes inference requests to model backends.
- **Pulse** is the modular coding-workbench/editor-engine source bundle. It remains vendored and under review; it is not runtime-enabled by this import.
- **Syntax AI Studio** is the NOVA developer interface. A direct FOX-to-Syntax bridge is not enabled by this repository change; configure and test that connection separately.

## Current integration state

- The FOX source ZIP from `ebk1996/fox_runtime` is copied byte-for-byte to `third_party/fox/fox-runtime.zip`.
- The archive is source input, not an installed Nightjar package.
- Nightjar does not launch FOX at boot.
- The build does not automatically install Python dependencies, start a model backend, download models, or open network ports for FOX.
- The source archive must be extracted, reviewed, and tested in an isolated environment before it is promoted as a supported bundled runtime.

## Extract and inspect

From the Nightjar source checkout:

```bash
mkdir -p /tmp/fox-review
unzip third_party/fox/fox-runtime.zip -d /tmp/fox-review
cd /tmp/fox-review/fox-runtime
find . -maxdepth 3 -type f -print | sort
```

Read the upstream `docs/SETUP.md` and `docs/USAGE.md`, inspect `pyproject.toml`, package dependencies, install hooks, and all executable scripts before installation.

## Isolated developer setup

Use a disposable virtual environment. Do not install into the system Python:

```bash
python3 -m venv .venv-fox
. .venv-fox/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

Run this only from the extracted FOX project directory after reviewing its package metadata and scripts. If dependency review is incomplete, keep the archive in the review workspace and do not run the install command.

## Configure a backend

Start exactly one backend you control and verify its documented local endpoint. Examples from the FOX project description include a llama-server endpoint such as `http://127.0.0.1:8081`, an Ollama service, or a vLLM server. Review the archive's `config/models.json` and `.env.example` and configure model aliases to match the backend that is actually running.

Do not assume a model is installed because an alias exists. Confirm the model is available from the backend before routing production prompts to it.

## Start and test

After reviewing the upstream setup and usage documents and configuring a backend:

```bash
fox serve
fox ps
fox run fox-coder "write a small healthcheck handler"
```

The exact alias must exist in the model registry. The example alias `fox-coder` is illustrative; verify or create it with the supplied configuration or `fox pull-alias` before using it.

## Security requirements

1. Bind FOX to loopback (`127.0.0.1`) unless there is a deliberate, separately secured network deployment.
2. Set a strong, unique `FOX_API_KEY` before exposing the API to any other process or user. The project supports bearer-token authentication on `/api/*` and `/v1/*` routes.
3. Never commit `.env`, API keys, kubeconfigs, model credentials, or private registry data.
4. Do not expose the gateway directly to the public internet. Use an authenticated reverse proxy, TLS, firewall restrictions, and explicit client authorization for remote access.
5. Treat plugins and workspace automation as privileged code. Review filesystem, terminal, and network permissions before enabling extensions.
6. Keep model backends bound to trusted interfaces and restrict access to their control APIs.
7. Audit request logs for accidental prompt or credential retention before enabling persistent logging.

## Troubleshooting

- **No models listed:** verify the backend process and endpoint, then check the FOX model alias registry.
- **Connection refused:** confirm the backend is listening at the configured host and port.
- **401 Unauthorized:** confirm `FOX_API_KEY` is set on FOX and the client sends the matching bearer token.
- **Streaming client mismatch:** use the Ollama-style `/api/chat` endpoint for NDJSON clients or the OpenAI-compatible `/v1/chat/completions` endpoint for SSE clients.
- **Slow inference:** check the selected backend, model size, context length, hardware acceleration, and memory availability.

## Upstream source

- Private source repository: https://github.com/ebk1996/fox_runtime
- Vendored archive: `third_party/fox/fox-runtime.zip`
- This guide describes the source package, not a security audit or a guarantee that every backend combination has passed CI.
