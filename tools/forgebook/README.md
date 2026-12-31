# NOVA FORGEBOOK — Raspberry Pi 5 device preparation

This is a first-device provisioning overlay for an existing **Raspberry Pi OS 64-bit** installation. It is not a Nightjar OS ARM64 image, a bootable installer, or proof that the FORGEBOOK chassis is physically qualified. The Pi provisioning checks run independently from the AMD64 Nightjar ISO build.

## Supported target
- Raspberry Pi 5
- 64-bit ARM userspace (`aarch64`)
- Raspberry Pi OS 64-bit or compatible Debian-based image

Flash the official Raspberry Pi OS 64-bit image using Raspberry Pi Imager first, boot the board, complete initial user setup and connect to the network. Copy this folder to the board, then run:

```bash
sudo bash tools/forgebook/prepare-pi5.sh
```

The firewall defaults to deny inbound traffic. SSH remains blocked unless explicitly enabled:

```bash
sudo NIGHTJAR_ALLOW_SSH=1 bash tools/forgebook/prepare-pi5.sh
```

Only enable SSH after configuring key-based authentication and confirming that the node is on a trusted network.

## What it does
- Verifies 64-bit ARM and Raspberry Pi 5 model before making changes.
- Installs baseline administration, development and security packages.
- Enables AppArmor, Fail2ban and unattended-upgrade timers.
- Applies conservative kernel/network sysctl defaults.
- Enables UFW with deny-incoming / allow-outgoing defaults; SSH is opt-in.

## What it does not do
- It does not install or claim support for Nightjar OS on ARM64.
- It does not configure a battery, charging circuit, USB-C PD board, display, keyboard, fan controller or multi-node power distribution.
- It does not create a cluster automatically or combine multiple Pis into one CPU/GPU.
- It does not validate Wi-Fi, Bluetooth, audio, suspend/resume, NVMe, thermals or the printed enclosure.

For DUO and CLUSTER, provision each Pi independently and assign its node role only after the internal switch, power rails, cooling and shutdown controls have been engineered and tested.

## Recovery and access warning
The script enables a deny-inbound firewall. If remote SSH access is required, explicitly set `NIGHTJAR_ALLOW_SSH=1` during provisioning. Keep local console access available during initial setup. Review the script before running it on an existing device.
