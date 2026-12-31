# Nightjar OS: Pulse coding engine integration

Pulse is a modular TypeScript coding-workbench foundation. The current upstream snapshot contains separate packages for:

- **Editor engine** — core editing buffer/runtime.
- **Plugin host** — plugin extension boundary.
- **Workspace daemon** — workspace-side service boundary.
- **DOM** — document/object model package.
- **Frame** — UI/runtime frame package.
- **Boot** — application bootstrap package.
- **Documentation bundles** — setup and usage guides for the package set.

The original package archives are preserved byte-for-byte in `third_party/pulse/archives/`. A separate `pulse-forge-llm.zip` source bundle adds a Python-based LoRA/SFT training, adapter-merge and evaluation workflow; see [PULSE-FORGE-LLM.md](PULSE-FORGE-LLM.md). These are vendored source inputs, not yet a built or enabled Nightjar subsystem. They must be unpacked, audited, dependency-locked, and exercised by CI before activation.

## Why Nightjar includes Pulse

Pulse can become the local coding-engine layer for Nightjar: a modular editor/runtime foundation that can connect to NOVA Syntax and the local developer workflow. Keeping engine, plugin host, workspace daemon, DOM, frame, and boot pieces separate makes upgrades and testing more manageable.

## Current status and safety

- Upstream archives copied from `ebk1996/pulse` main without modifying their bytes.
- No archive is executed during OS boot or installation.
- No workspace daemon launches automatically.
- No plugin is granted filesystem, terminal, network, or credential access by this import.
- This is a source-vendoring milestone, not a claim of a finished editor product.

## Inspect the updated source bundles

The Nightjar source tree vendors the current Pulse archive set from `ebk1996/pulse` main:

- `pulse-boot.zip`
- `pulse-editor-engine.zip`
- `pulse-editor-plugin-host.zip`
- `pulse-editor-workspace-daemon.zip`
- `pulse-dom.zip`
- `pulse-frame.zip`
- `pulse-docs.zip`
- `pulse-editor-docs.zip`
- `pulse-forge-llm.zip` (Pulse Forge LLM training/evaluation source bundle)

First verify ZIP integrity and list the contents without executing package scripts:

```bash
for archive in third_party/pulse/archives/*.zip; do
  unzip -t "$archive" || exit 1
  unzip -Z1 "$archive" | sort
 done
```

Archive file listings were checked against the current Pulse `main` snapshot. Each functional module ZIP currently contains one TypeScript source file plus a README and setup/usage documents; the two documentation bundles contain README and guides only. The current ZIPs do not include `package.json` files or lockfiles, so they are source snapshots—not independently installable npm packages yet.

Extract each bundle into a temporary review directory. Create and review explicit package manifests, dependency versions, scripts and a lockfile before running `npm install`, `npm ci`, or any build script. Keep the review separate from the Nightjar boot image until the package boundaries and sandbox model are understood.

## Next engineering stage

1. Extract archives into a review workspace and preserve the upstream MIT license.
2. Add the missing package manifests and workspace structure, then review dependencies and lifecycle scripts.
3. Define a supported Node.js version, lockfile, and reproducible build process.
4. Add build, unit, dependency, and security checks per package.
5. Implement an explicit user-launched Nightjar Developer Studio.
6. Sandbox plugin execution and require explicit permission for filesystem, terminal, and network access.
7. Connect to NOVA Syntax only through a documented authenticated local bridge; bind local services to loopback by default.

## Upstream

https://github.com/ebk1996/pulse
