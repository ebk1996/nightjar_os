#!/usr/bin/env bash
# Builds the Nightjar OS live/installer ISO.
# Run on Debian 13 (trixie):  sudo ./build-nightjar.sh
set -euo pipefail

[[ $EUID -eq 0 ]] || { echo "Run with sudo."; exit 1; }

apt-get update
apt-get install -y live-build

mkdir -p nightjar-build
cd nightjar-build
lb clean

lb config \
  --distribution trixie \
  --archive-areas "main contrib non-free-firmware" \
  --mirror-bootstrap "https://deb.debian.org/debian/" \
  --mirror-chroot "https://deb.debian.org/debian/" \
  --mirror-binary "https://deb.debian.org/debian/" \
  --mirror-chroot-security "https://security.debian.org/debian-security/" \
  --mirror-binary-security "https://security.debian.org/debian-security/" \
  --mirror-debian-installer "https://deb.debian.org/debian/" \
  --debian-installer live \
  --linux-packages linux-image \
  --linux-flavours amd64 \
  --iso-application "Nightjar OS" \
  --iso-publisher "NOVA" \
  --iso-volume NIGHTJAR \
  --bootappend-live "boot=live components hostname=nightjar"

# Inspect and neutralize Ubuntu-only live package defaults on the Ubuntu CI host.
echo "Live-build package configuration references:"
grep -R -n -i -E "casper|linux-generic|LB_LIVE_PACKAGES" config /etc/live 2>/dev/null || true
export LB_LIVE_PACKAGES=""

# Packages
mkdir -p config/package-lists
cat > config/package-lists/nightjar.list.chroot <<'EOF'
task-xfce-desktop
firmware-linux
firmware-iwlwifi
cryptsetup
cryptsetup-initramfs
lvm2
ufw
apparmor
apparmor-utils
firejail
nmap
wireshark
tcpdump
git
curl
vim
python3
python3-venv
nodejs
npm
openssh-client
jq
htop
btop
qemu-system-x86
qemu-utils
libvirt-daemon-system
libvirt-clients
virtinst
virt-manager
podman
live-boot
live-config
linux-image-amd64
EOF

# Debian live systems use live-boot, not Ubuntu's casper or linux-generic.
# Strip Ubuntu-only defaults if they were introduced by the host live-build config.
find config/package-lists -type f -name '*.list*' -print0 | while IFS= read -r -d '' list; do
  sed -i -E '/^(casper|linux-generic)$/d' "$list"
done
echo "Nightjar package lists:"
find config/package-lists -type f -maxdepth 1 -print -exec sed -n '1,120p' {} \;

# Kernel and network hardening
mkdir -p config/includes.chroot/etc/sysctl.d
cat > config/includes.chroot/etc/sysctl.d/99-nightjar.conf <<'EOF'
kernel.kptr_restrict = 2
kernel.dmesg_restrict = 1
kernel.unprivileged_bpf_disabled = 1
kernel.yama.ptrace_scope = 1
net.core.bpf_jit_harden = 2
net.ipv4.conf.all.rp_filter = 1
net.ipv4.conf.all.accept_redirects = 0
net.ipv6.conf.all.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
EOF

# Firewall on by default, plus branding
mkdir -p config/hooks/normal
cat > config/hooks/normal/0500-nightjar.hook.chroot <<'EOF'
#!/bin/sh
set -e
# Start with a deny-incoming firewall policy; users can add only the inbound
# services they intentionally expose after installation.
ufw --force default deny incoming
ufw --force default allow outgoing
ufw --force default deny routed
sed -i 's/^ENABLED=.*/ENABLED=yes/' /etc/ufw/ufw.conf
systemctl enable ufw
systemctl enable apparmor
echo "Nightjar OS (based on Debian 13)" > /etc/issue
EOF
chmod +x config/hooks/normal/0500-nightjar.hook.chroot

lb build

echo "Done. ISO is in: $(pwd)"
ls -lh ./*.iso
