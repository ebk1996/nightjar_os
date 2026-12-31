#!/usr/bin/env bash
# Prepare an existing Raspberry Pi OS 64-bit installation for NOVA FORGEBOOK.
# This is a provisioning overlay, NOT a Nightjar ARM64 installer or OS image.
set -euo pipefail

fail() { echo "ERROR: $*" >&2; exit 1; }

[[ "${EUID}" -eq 0 ]] || fail "Run with sudo."
[[ "$(uname -m)" == "aarch64" ]] || fail "Requires a 64-bit ARM userspace (aarch64)."

MODEL=""
if [[ -r /proc/device-tree/model ]]; then
  MODEL="$(tr -d '\0' </proc/device-tree/model)"
fi
[[ "$MODEL" == *"Raspberry Pi 5"* ]] || fail "This profile is for Raspberry Pi 5 hardware; detected: ${MODEL:-unknown}."

if [[ ! -r /etc/os-release ]]; then
  fail "Cannot identify the installed operating system."
fi
. /etc/os-release
case "${ID:-} ${ID_LIKE:-} ${NAME:-}" in
  *raspbian*|*debian*|*"Raspberry Pi OS"*) ;;
  *) fail "Use Raspberry Pi OS 64-bit or a compatible Debian-based image." ;;
esac

echo "Preparing NOVA FORGEBOOK node on: $MODEL"
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y \
  ufw apparmor apparmor-utils fail2ban unattended-upgrades \
  git curl vim ca-certificates jq htop btop \
  python3 python3-venv python3-pip nodejs npm

# Conservative host hardening. These settings are intentionally modest and
# should be validated against any specialist networking or container workloads.
install -d -m 0755 /etc/sysctl.d
cat >/etc/sysctl.d/99-nightjar-forgebook.conf <<'EOF'
kernel.kptr_restrict = 2
kernel.dmesg_restrict = 1
kernel.yama.ptrace_scope = 1
net.ipv4.conf.all.accept_redirects = 0
net.ipv6.conf.all.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
EOF
sysctl --system

systemctl enable --now apparmor
systemctl enable --now fail2ban
systemctl enable --now apt-daily.timer apt-daily-upgrade.timer

# Default deny inbound traffic. SSH is opt-in to avoid exposing a new node.
ufw --force default deny incoming
ufw --force default allow outgoing
ufw --force default deny routed
if [[ "${NIGHTJAR_ALLOW_SSH:-0}" == "1" ]]; then
  ufw allow OpenSSH
  echo "SSH inbound allowed by explicit NIGHTJAR_ALLOW_SSH=1."
else
  echo "SSH inbound remains blocked. Use local console, or rerun with NIGHTJAR_ALLOW_SSH=1 if remote administration is required."
fi
ufw --force enable

echo "NOVA FORGEBOOK Pi 5 provisioning complete."
echo "This script does not install Nightjar OS, configure a battery, or qualify the hardware."
