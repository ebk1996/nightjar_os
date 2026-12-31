#!/usr/bin/env bash
# Builds the Nightjar OS live/installer ISO.
# Run on Debian or Ubuntu hosts:  sudo ./build-nightjar.sh
set -euo pipefail

[[ $EUID -eq 0 ]] || { echo "Run with sudo."; exit 1; }

apt-get update
apt-get install -y live-build

mkdir -p nightjar-build
cd nightjar-build
lb clean
rm -rf config

lb config \
  --mode debian \
  --distribution trixie \
  --archive-areas "main contrib non-free-firmware" \
  --debian-installer live \
  --security false \
  --apt-indices false \
  --linux-packages none \
  --initsystem systemd \
  --iso-application "Nightjar OS" \
  --iso-publisher "NOVA" \
  --iso-volume NIGHTJAR \
  --bootappend-live "boot=live components hostname=nightjar"

# Debian 13 renamed the security suite to trixie-security. Disable the
# obsolete live-build trixie/updates default and add the correct signed source.
mkdir -p config/archives
cat > config/archives/security.list.chroot <<'EOF'
deb http://security.debian.org/debian-security trixie-security main contrib non-free-firmware
EOF

# Packages
mkdir -p config/package-lists
cat > config/package-lists/nightjar.list.chroot <<'EOF'
task-xfce-desktop
linux-image-amd64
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
EOF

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
