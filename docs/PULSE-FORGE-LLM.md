# Pulse Forge LLM

Pulse Forge LLM is a companion source bundle in the NOVA Pulse repository. It is separate from the TypeScript Pulse editor/workbench packages.

## What is in the source bundle

The upstream archive `pulse-forge-llm.zip` contains:

- A Python project definition (`pyproject.toml`) and `pulse_forge` source package.
- A training entry point (`train.py`) and LoRA/SFT configuration (`configs/lora_sft.yaml`).
- An adapter merge utility (`merge.py`) and evaluation utility (`eval.py`).
- Example training and evaluation JSONL data.
- A Modelfile template and setup/usage documentation.

This is a model-training and evaluation workflow, not a ready-to-run LLM server. The small source archive does not include model weights or a pretrained model. It does not replace FOX, Ollama, llama.cpp, or vLLM.

## Download the source

The canonical source archive is maintained in the private repository:

- [Download pulse-forge-llm.zip from Pulse](https://github.com/ebk1996/pulse/raw/refs/heads/main/pulse-forge-llm.zip)
- [Open the Pulse source repository](https://github.com/ebk1996/pulse)

The source download requires GitHub access to the private repository. A public customer download will be enabled only after the archive passes CI, dependency and licensing review, and a public release artifact has been published and verified.

## How it fits the NOVA stack

- **Pulse Editor Engine** provides the modular TypeScript editing/workbench source.
- **Pulse Forge LLM** provides the separate Python training, adapter-merge and evaluation workflow.
- **FOX Runtime** is the inference gateway for already available models and backend servers.
- **NOVA Syntax AI Studio** is the developer-facing interface and local model workspace.
- **Nightjar OS** is the local Linux workstation where these tools may eventually be run under the operator's control.

These boundaries are intentional: training a model, serving a model, and editing code are different workloads and should not be coupled into one automatically-started service.

## Safe review workflow

1. Download the archive and inspect its file list before extraction.
2. Read the bundled `docs/SETUP.md` and `docs/USAGE.md`.
3. Review `pyproject.toml`, dependency versions, build backends, scripts, and all Python source.
4. Use a disposable virtual environment and a pinned dependency lockfile after the review.
5. Use only training/evaluation data that you own or are authorized to process; inspect sample data and remove secrets or personal data.
6. Run unit tests and a small evaluation in an isolated workspace before using real model files.
7. Verify model and adapter compatibility before merging or exporting an adapter.
8. Keep any model server and training endpoints bound to loopback unless a separate authenticated deployment is intentionally configured.

Do not run the training, merge, or evaluation scripts on a production workstation until their dependencies and code have been reviewed. Nightjar does not install this bundle, download models, launch training jobs, or start an inference server automatically.

## Current status

- Source archive copied byte-for-byte from `ebk1996/pulse` into `third_party/pulse/archives/pulse-forge-llm.zip`.
- CI is configured to check ZIP integrity, safe archive paths, and required source files.
- No training job, dependency installation, model download, adapter merge, or inference test is claimed as complete.
- The bundle is not yet activated in Nightjar or NOVA Syntax.
