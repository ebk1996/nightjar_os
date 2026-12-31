# iBox for Nightjar OS

iBox is a small desktop virtual-machine manager for Linux. It uses QEMU/KVM to run Nightjar OS in a window on an existing Linux computer, so you can try Nightjar without repartitioning or replacing your host operating system.

## Compatibility

- Linux host: Debian, Ubuntu or Kali (Debian-family systems with APT).
- Host architecture: x86-64 / amd64.
- Desktop session with a graphical display.
- QEMU and Python 3 with Tkinter.
- KVM acceleration is used when /dev/kvm is accessible. Without KVM, QEMU falls back to software emulation and may be very slow.
- The VM uses QEMU user-mode NAT networking. It is not a bridged LAN host or a Stratus compute node.

## Install

1. Download `iBox-linux-x86_64.zip` from the Nightjar OS GitHub Release.
2. Extract it.
3. Open a terminal in the extracted `ibox` folder.
4. Run:

```bash
bash install.sh
```

The installer uses APT and sudo to install QEMU, QEMU utilities and Tkinter. It installs the `ibox` launcher into `~/.local/bin`. If it adds your account to the `kvm` group, log out and back in before expecting hardware acceleration.

## Try Nightjar OS

1. Download the Nightjar `nightjar-amd64.iso` from the same release.
2. Open iBox from your desktop application menu, or run `~/.local/bin/ibox`.
3. Select **New**. Keep the suggested name or choose your own, select the Nightjar ISO, and assign RAM, CPU cores and virtual disk size.
4. Select the new VM and press **Start**. Nightjar boots in its own window from the ISO.
5. Explore the live environment first. This does not install Nightjar on your physical computer.
6. To keep a virtual installation, run the Nightjar installer inside the VM and install to the VM's virtual disk. Do not select a physical host disk.
7. Shut the VM down cleanly. Select it in iBox, choose **Boot: ISO/Disk** until it displays **Disk**, then press **Start** to boot the installed virtual system.

## VM controls

- **Start**: start the selected virtual machine.
- **Shut down**: request a guest operating-system shutdown.
- **Force off**: immediately cut VM power; unsaved work can be lost.
- **Boot: ISO/Disk**: switch between booting the installer ISO and the virtual disk. The VM must be off.
- **Snapshot**: save a named qcow2 disk snapshot while the VM is off.
- **Restore**: restore a named snapshot while the VM is off; later disk changes are discarded.
- **Delete**: permanently remove the selected VM and its virtual disk while it is off.

VM files live under `~/.ibox/`. Back up this directory if you need to preserve virtual machines.

## Important boundaries

- iBox is a local desktop VM manager. It does not provision cloud VMs, enroll hosts into NOVA Stratus, or create billable infrastructure.
- The VM disk is a virtual disk file stored on the host. Choose a sensible size and keep enough free host storage.
- Snapshots are not backups. Keep separate backups of anything important.
- Only boot ISO images you trust. Use network diagnostic tools only on systems and networks you are authorized to test.
- Nightjar's LUKS tools do not mean the VM disk is automatically encrypted. Choose encryption deliberately during installation if supported by the installer and desired.
- This initial iBox release targets x86-64 and legacy BIOS boot. UEFI, ARM hosts, Windows/macOS hosts, USB passthrough and advanced network bridging are not supported in this release.
