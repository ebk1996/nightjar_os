# Nightjar OS feature inventory

This document describes what the current build script actually configures.

## Base and desktop

- Debian 13 (Trixie)
- Debian Live build system
- XFCE desktop task
- Linux firmware metapackage and Intel wireless firmware package

## Security and system administration

- cryptsetup and cryptsetup-initramfs
- LVM2
- UFW enabled with deny-incoming, allow-outgoing and deny-routed defaults
- AppArmor and AppArmor utilities, with the AppArmor service enabled
- Firejail
- Sysctl settings:
  - Restrict kernel pointer exposure
  - Restrict access to kernel logs
  - Disable unprivileged BPF
  - Restrict ptrace
  - Harden the BPF JIT
  - Enable IPv4 reverse-path filtering
  - Disable IPv4/IPv6 ICMP redirects and IPv4 send redirects

## Development and diagnostics

- Git, curl, Vim
- Python 3 and venv
- Node.js and npm
- Nmap, Wireshark, tcpdump

## Local virtualization and containers

- QEMU/KVM system virtualization (qemu-system-x86, qemu-utils); hardware acceleration requires CPU virtualization support and accessible /dev/kvm.
- libvirt daemon and client tools (libvirt-daemon-system, libvirt-clients).
- Virtual machine installation and management tools (virtinst, virt-manager).
- Podman for local container workloads.
- iBox remains an optional separate desktop helper; it is not required to use QEMU or libvirt and does not provision cloud infrastructure.

## Not currently included

The current source does not configure automatic updates, full-disk encryption during installation, custom desktop artwork, a custom installer UI, secure-boot signing, a recovery environment, or a managed update channel. These should not be advertised as implemented until they are added and tested.
