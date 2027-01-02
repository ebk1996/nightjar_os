# Nightjar OS

Nightjar OS is a Debian 13 (Trixie)-based live/installer Linux image built with Debian Live (`live-build`). Its initial desktop is XFCE, with a practical developer, administration, and defensive-security toolset.

> **Project status:** Build configuration and source script are committed. An ISO is not included in this repository yet. Use the build instructions below or run the GitHub Actions workflow to produce a downloadable build artifact.

## Highlights

- **Debian 13 base:** Uses Debian Trixie and Debian Live.
- **XFCE desktop:** A lightweight graphical desktop environment.
- **Firmware support:** Includes the Linux firmware metapackage and Intel wireless firmware.
- **Storage tools:** Includes LUKS-related cryptsetup tooling and LVM2.
- **Host protections:** Ships a sysctl hardening profile for kernel information exposure, ptrace, unprivileged BPF, and network redirects.
- **Firewall:** Enables UFW with deny-incoming, allow-outgoing and deny-routed defaults.
- **Security tools:** Includes AppArmor, AppArmor utilities, and Firejail.
- **Developer toolkit:** Includes Git, curl, Vim, Python 3/venv, Node.js, and npm.
- **Architecture status:** The current published build workflow targets AMD64. Raspberry Pi 5 / ARM64 is not supported by the current ISO; a separate device image and hardware validation are required.
- **Network diagnostics:** Includes Nmap, Wireshark, and tcpdump.
- **Local virtualization:** Includes QEMU/KVM, libvirt, virt-install and virt-manager; hardware acceleration depends on host CPU and /dev/kvm access.
- **Containers:** Includes Podman for local container workflows.

## Companion developer and cluster tools

Nightjar's companion tools are optional. They are not all installed or launched by the base OS image.

- **iBox** — local QEMU/KVM virtual-machine helper for safely testing Nightjar. See [tools/ibox/README.md](tools/ibox/README.md). It is not a cloud VM or Kubernetes service.
- **NOVA Personal Server** — optional, per-user local service with a loopback-only, authenticated host-status API and opt-in systemd startup. Its first milestone is read-only; terminal and VM-management APIs are separate future capabilities. See [tools/personal-server/README.md](tools/personal-server/README.md).
- **Pulse** — modular TypeScript coding-engine source bundles (editor engine, plugin host, workspace daemon, DOM, frame and boot). The source is vendored under [third_party/pulse](third_party/pulse/README.md). See [docs/PULSE-INTEGRATION.md](docs/PULSE-INTEGRATION.md) for the editor integration plan.
- **Pulse Forge LLM** — a separate Python source bundle for LoRA/SFT training workflows, adapter merging and evaluation. It is documented in [docs/PULSE-FORGE-LLM.md](docs/PULSE-FORGE-LLM.md) and vendored under `third_party/pulse/archives/pulse-forge-llm.zip`. It is source-only: no model weights are included and it is not installed or executed by Nightjar.
- **LightKube** — optional Python Kubernetes API client with a read-only Node/Namespace inventory helper. See [tools/lightkube/README.md](tools/lightkube/README.md) and [docs/LIGHTKUBE.md](docs/LIGHTKUBE.md). It works against an existing Kubernetes/OKD cluster; it does not install one.

## FOX local AI runtime

Nightjar also vendors the FOX runtime source archive under [third_party/fox](third_party/fox/README.md). FOX is an optional local inference gateway and CLI that can route requests to llama.cpp/llama-server, vLLM, or Ollama and expose Ollama-style NDJSON plus OpenAI-compatible SSE APIs. It is not installed or started automatically. Read [docs/FOX-RUNTIME.md](docs/FOX-RUNTIME.md) before extracting or running it; authentication, loopback binding, backend isolation, and API exposure must be configured deliberately.

See [docs/RELEASE-PUBLISHING.md](docs/RELEASE-PUBLISHING.md) for the one-time, least-privilege setup of the public release publisher secret.

## Build locally

Build on a Debian 13 (Trixie) machine or VM with internet access and sufficient free disk space. The build script requires root because Debian Live installs packages and creates the filesystem image.

```bash
git clone https://github.com/ebk1996/nightjar_os.git
cd nightjar_os
sudo ./build-nightjar.sh
```

The script installs `live-build`, configures the live image, and runs `lb build`. The resulting ISO is written under `nightjar-build/`.

For a clean rebuild, the script runs `lb clean` before configuring the image.

## Build with GitHub Actions

Open the **Actions** tab and run **Build Nightjar OS and publish downloads** using **Run workflow**. A successful run uploads the ISO, iBox and NOVA Personal Server package, checksums and build metadata as the `nightjar-os-and-ibox` artifact. Pushes to `main` also trigger the build.

## Important notes

- The current configuration is a starting point, not a security certification or a guarantee that every device will be supported.
- UFW is enabled in the image; no inbound allow-rules are added by this configuration.
- The current script includes the Debian Live installer option. Test the resulting ISO in a virtual machine before installing it on physical hardware.
- The repository contains build inputs, not a prebuilt ISO. Downloadable ISO artifacts are generated by successful workflow runs.
- Review package licensing, firmware redistribution terms, and Debian Live behavior before distributing images publicly.

## Project layout

- `build-nightjar.sh` — canonical build script.
- `.github/workflows/build-iso.yml` — automated ISO, iBox package and public-release workflow.
- `tools/ibox/` — iBox companion VM utility.
- `tools/personal-server/` — optional shared NOVA Personal Server core and user service.
- `tools/lightkube/` — optional read-only Kubernetes inventory utility.
- `third_party/pulse/archives/` — vendored Pulse source bundles for review.
- `docs/BUILD.md` — build and validation notes.
- `docs/FEATURES.md` — current feature inventory and scope.
