# Nightjar OS: Pulse coding engine integration

Pulse is a modular TypeScript coding-workbench foundation. The current upstream snapshot contains separate packages for:

- **Editor engine** — core editing buffer/runtime.
- **Plugin host** — plugin extension boundary.
- **Workspace daemon** — workspace-side service boundary.
- **DOM** — document/object model package.
- **Frame** — UI/runtime frame package.
- **Boot** — application bootstrap package.
- **Documentation bundles** — setup and usage guides for the package set.

The original package archives are preserved byte-for-byte in `third_party/pulse/archives/`. They are vendored source inputs, not yet a built or enabled Nightjar subsystem. They must be unpacked, audited, dependency-locked, and exercised by CI before activation.

## Why Nightjar includes Pulse

Pulse can become the local coding-engine layer for Nightjar: a modular editor/runtime foundation that can connect to NOVA Syntax and the local developer workflow. Keeping engine, plugin host, workspace daemon, DOM, frame, and boot pieces separate makes upgrades and testing more manageable.

## Current status and safety

- Upstream archives copied from `ebk1996/pulse` main without modifying their bytes.
- No archive is executed during OS boot or installation.
- No workspace daemon launches automatically.
- No plugin is granted filesystem, terminal, network, or credential access by this import.
- This is a source-vendoring milestone, not a claim of a finished editor product.

## Next engineering stage

1. Extract archives into a review workspace and preserve the upstream MIT license.
2. Inspect package manifests, dependencies, scripts, and build outputs.
3. Define a supported Node.js version and lockfile.
4. Add build, unit, dependency, and security checks per package.
5. Implement an explicit user-launched Nightjar Developer Studio.
6. Sandbox plugin execution and require explicit permission for filesystem, terminal, and network access.
7. Connect to NOVA Syntax only through a documented authenticated local bridge; bind local services to loopback by default.

## Upstream

https://github.com/ebk1996/pulse
