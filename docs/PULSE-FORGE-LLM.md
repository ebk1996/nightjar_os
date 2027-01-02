# Pulse Forge LLM

Pulse Forge LLM is a companion source bundle in the NOVA Pulse repository. It is separate from the TypeScript Pulse editor/workbench packages.

## What is in the source bundle

The upstream archive `pulse-forge-llm.zip` contains:

- A Python project definition (`pyproject.toml`) and `pulse_forge` source package.
- A training entry point (`train.py`) and LoRA/SFT configuration (`configs/lora_sft.yaml`).
- An adapter merge utility (`merge.py`) and evaluation utility (`eval.py`).
- Example training and evaluation JSONL data.
- A Modelfile template and setup/usage documentation.

This is a model-training and evaluation workflow, not a ready-to-run LLM server. The source archive does not include model weights or a pretrained model. It does not replace FOX, Ollama, llama.cpp, or vLLM.

## Download the source

The canonical source archive is maintained in the public repository:

- [Download pulse-forge-llm.zip from Pulse](https://github.com/ebk1996/pulse/raw/refs/heads/main/pulse-forge-llm.zip)
- [Open the Pulse source repository](https://github.com/ebk1996/pulse)

The source repository and ZIP are public and can be downloaded without repository membership. This is a source-code download, not a signed installer or packaged model release.

## How it fits the NOVA stack

- **Pulse Editor Engine** provides the modular TypeScript editing/workbench source.
- **Pulse Forge LLM** provides the separate Python training, adapter-merge and evaluation workflow.
- **FOX Runtime** is the inference gateway for already available models and backend servers.
- **NOVA Syntax AI Studio** is the developer-facing interface and local model workspace.
- **Nightjar OS** is the local Linux workstation where these tools may eventually be run under the operator's control.

Training, model serving, and code editing are separate workloads. Pulse Forge must not be treated as an inference server or automatically started as a system service.

## Validation currently automated

The Nightjar workflow `.github/workflows/validate-vendored-runtimes.yml` now has a dedicated Pulse Forge static-review job. It:

1. Extracts the vendored ZIP into the ephemeral GitHub Actions runner workspace.
2. Parses `pyproject.toml` using Python's standard-library TOML parser.
3. Reports declared project dependencies for review.
4. Compiles the Python source tree to bytecode as a syntax check.

The job does **not** install dependencies, invoke project entry points, run training/merge/evaluation, download weights, or start a server. A successful static check is not a dependency-security audit, unit-test result, model-compatibility result, or runtime certification.

## Remaining activation gates

1. Human-review every dependency, version constraint, build backend, entry point, and transitive install requirement.
2. Add a reviewed, pinned lockfile and license/provenance inventory.
3. Add isolated unit tests and security/dependency scanning after the dependency set is approved.
4. Select and document a supported base model, tokenizer, adapter target modules, precision, and hardware profile.
5. Run a small authorized-data training/evaluation smoke test in a disposable environment.
6. Verify adapter merge and inference compatibility against a separately installed model runtime.
7. Only then add an explicit, user-launched Nightjar integration. Keep model servers and training endpoints bound to loopback unless authenticated remote access is intentionally configured.

Until those gates pass, Pulse Forge remains **vendored source with static CI validation only**. Nightjar does not install it, download model weights, launch training jobs, merge adapters, or start an inference server automatically. No runtime activation is claimed.
