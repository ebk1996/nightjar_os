#!/usr/bin/env bash
# Install iBox for the current user on Debian, Ubuntu or Kali.
set -euo pipefail

if [[ "$(uname -m)" != "x86_64" ]]; then
  echo "iBox currently supports x86-64 Linux hosts only." >&2
  exit 1
fi
for cmd in apt-get sudo; do
  command -v "$cmd" >/dev/null || { echo "Missing required command: $cmd" >&2; exit 1; }
done

src="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
sudo apt-get update
sudo apt-get install -y qemu-system-x86 qemu-system-gui qemu-utils python3 python3-tk

mkdir -p "$HOME/.local/bin" "$HOME/.local/share/applications"
install -m 0755 "$src/ibox.py" "$HOME/.local/bin/ibox"
cat > "$HOME/.local/share/applications/ibox.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=iBox
Comment=Run Nightjar OS virtual machines
Exec=$HOME/.local/bin/ibox
Icon=computer
Terminal=false
Categories=System;Emulator;
DESK

if [[ -e /dev/kvm ]] && ! [[ -r /dev/kvm && -w /dev/kvm ]]; then
  sudo usermod -aG kvm "$USER"
  echo "Added $USER to the kvm group. Log out and back in to apply the change."
fi

echo "iBox installed. Open it from your app menu or run: $HOME/.local/bin/ibox"
