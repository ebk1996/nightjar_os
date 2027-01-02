# Build and validation

## Requirements

- Debian 13 (Trixie) host or compatible build environment
- Root privileges
- Network access to Debian package repositories
- Adequate free disk space for package downloads, the live filesystem, and ISO output

## Build

Run:

```bash
sudo ./build-nightjar.sh
```

The script installs `live-build`, creates `nightjar-build/`, cleans any previous live-build state there, configures Debian Trixie, writes the package list, sysctl profile, and chroot hook, then invokes `lb build`. The image package list includes the XFCE desktop, developer and network-diagnostic tools, QEMU/KVM, libvirt, virt-manager and Podman. Hardware acceleration requires a compatible CPU and accessible `/dev/kvm`.

## Architecture support boundary

The current GitHub release workflow builds an **AMD64** Debian Live ISO. It is not a Raspberry Pi 5 / ARM64 image and must not be flashed to a Pi. FORGEBOOK support requires a separate Raspberry Pi 5 bootable image path (firmware, device tree, kernel, boot partition and installer/media layout) plus physical-device validation for graphics, Wi-Fi, audio, storage, cooling and power management.

## Validation checklist

Before distributing a build:

1. Confirm the workflow completed successfully and download the ISO artifact.
2. Verify the ISO and iBox ZIP exist and validate both entries in `SHA256SUMS` with `sha256sum --check SHA256SUMS`.
3. Boot the ISO in a disposable virtual machine using both BIOS and UEFI where available.
4. Confirm the XFCE session starts and networking works in the test VM.
5. Check that expected packages are installed.
6. Verify the UFW service state and inspect its rules; do not assume enabled means a complete firewall policy.
7. Confirm the sysctl values are applied and check logs for rejected settings.
8. Exercise the live/installer path in a disposable virtual disk; never test installation against a machine containing needed data.
9. Test suspend, graphics, audio, Wi-Fi, and storage on representative physical hardware before calling hardware support broad.

## Reproducibility and release records

A successful build is not automatically reproducible or production-certified. For each release, retain the source commit, workflow run, ISO checksum, build date, and VM test results. Do not publish an ISO as a stable release until those checks have been completed.
