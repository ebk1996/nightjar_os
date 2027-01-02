# NOVA Personal Server

NOVA Personal Server is the shared, optional local service foundation for Nightjar OS and iBox.

## Current milestone: Core v0.1

This milestone provides a **loopback-only, read-only host status API** and an optional systemd user service. It deliberately does not expose a terminal, execute commands, manage VMs, or accept remote connections yet.

- Binds only to `127.0.0.1`.
- Creates a random bearer token in `~/.config/nova/personal-server.token` with file mode `0600`.
- `GET /health` reports service health.
- `GET /v1/status` requires the bearer token and reports basic host, memory and home-disk information.
- No CORS headers, shell execution, remote bind option, or write API.
- systemd user service is installed but **not enabled automatically**.

## Install

On Debian, Ubuntu, Kali or Nightjar:

```bash
bash install.sh
```

The installer does not enable or start the service.

## Start and manage

```bash
systemctl --user start nova-personal-server
systemctl --user status nova-personal-server
nova-personal-server status
systemctl --user stop nova-personal-server
```

Optional automatic startup:

```bash
systemctl --user enable --now nova-personal-server
```

Disable automatic startup:

```bash
systemctl --user disable --now nova-personal-server
```

To allow a user service to start at boot without an interactive login, a user may explicitly enable lingering:

```bash
loginctl enable-linger "$USER"
```

Lingering is not enabled by the installer.

## API

- `GET http://127.0.0.1:8765/health` — health probe.
- `GET http://127.0.0.1:8765/v1/status` — authenticated status JSON.

The status token is stored at `~/.config/nova/personal-server.token`. Do not share it or expose it in logs. The API currently has no remote access mode.

## Architecture and roadmap

The service is intended to become the shared local API consumed by Nightjar's desktop experience and iBox. Keep product-specific UI separate from the core service.

1. Core status service and opt-in lifecycle (this milestone).
2. Authenticated PTY terminal sessions with explicit session lifecycle, per-user permissions, audit events and resource/time limits.
3. iBox VM inventory and lifecycle integration through a dedicated backend adapter (QEMU/KVM remains the VM engine).
4. Nightjar desktop controls and project workspace integration.
5. Optional RHEL-compatible host support and Kickstart-based provisioning. Kickstart is an installer/provisioning mechanism, not a hypervisor.

## Security

This service is intentionally limited. Do not add arbitrary command execution or remote binding to the status API. Terminal and VM actions must be implemented as separately authorized capabilities, not by turning this endpoint into a generic shell. Treat snapshots as recovery aids, not backups.
