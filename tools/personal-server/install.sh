#!/usr/bin/env bash
# Install NOVA Personal Server for the current Linux user.
set -euo pipefail

src="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
command -v python3 >/dev/null || { echo "Python 3 is required." >&2; exit 1; }
command -v systemctl >/dev/null || { echo "systemd user services are required." >&2; exit 1; }

mkdir -p "$HOME/.local/bin" "$HOME/.config/systemd/user" "$HOME/.config/nova"
install -m 0755 "$src/nova_personal_server.py" "$HOME/.local/bin/nova-personal-server"
install -m 0644 "$src/nova-personal-server.service" "$HOME/.config/systemd/user/nova-personal-server.service"
chmod 0700 "$HOME/.config/nova"
systemctl --user daemon-reload

echo "NOVA Personal Server installed."
echo "It is NOT enabled at startup. Start manually with:"
echo "  systemctl --user start nova-personal-server"
echo "Enable optional automatic startup with:"
echo "  systemctl --user enable --now nova-personal-server"
echo "View status with:"
echo "  nova-personal-server status"
