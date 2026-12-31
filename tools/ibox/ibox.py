#!/usr/bin/env python3
"""iBox - a small QEMU/KVM desktop VM manager for Nightjar OS."""
import json
import os
import re
import shutil
import socket
import subprocess
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

HOME = Path(os.environ.get("IBOX_HOME", Path.home() / ".ibox"))
NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,31}")


def vm_dir(name):
    if not NAME_RE.fullmatch(name):
        raise ValueError("Name must be 1-32 letters, numbers, - or _.")
    return HOME / name


def list_vms():
    return sorted(p.parent.name for p in HOME.glob("*/vm.json"))


def load(name):
    return json.loads((vm_dir(name) / "vm.json").read_text())


def save(cfg):
    (vm_dir(cfg["name"]) / "vm.json").write_text(json.dumps(cfg, indent=2))


def qemu_img(*args):
    r = subprocess.run(["qemu-img", *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or "qemu-img failed")
    return r.stdout


def create(name, ram_mb, cpus, disk_gb, iso):
    folder = vm_dir(name)
    if folder.exists():
        raise ValueError("A machine with that name already exists.")
    if ram_mb < 512 or cpus < 1 or disk_gb < 1:
        raise ValueError("Need at least 512 MB RAM, 1 CPU and 1 GB disk.")
    if not Path(iso).is_file() or Path(iso).suffix.lower() != ".iso":
        raise ValueError("Choose an existing .iso image.")
    folder.mkdir(parents=True)
    try:
        qemu_img("create", "-f", "qcow2", folder / "disk.qcow2", f"{disk_gb}G")
        save({"name": name, "ram": ram_mb, "cpus": cpus,
              "iso": str(Path(iso).resolve()), "boot_iso": True})
    except Exception:
        shutil.rmtree(folder, ignore_errors=True)
        raise


def is_running(name):
    pidfile = vm_dir(name) / "qemu.pid"
    try:
        pid = int(pidfile.read_text())
        args = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
    except (OSError, ValueError):
        return False
    return os.fsencode(pidfile) in args


def esc(path):
    return str(path).replace(",", ",,")


def command(cfg, display="gtk"):
    folder = vm_dir(cfg["name"])
    kvm = os.access("/dev/kvm", os.R_OK | os.W_OK)
    cmd = ["qemu-system-x86_64", "-name", cfg["name"], "-machine", "q35",
           "-accel", "kvm" if kvm else "tcg", "-cpu", "host" if kvm else "max",
           "-m", str(cfg["ram"]), "-smp", str(cfg["cpus"]),
           "-drive", f"file={esc(folder / 'disk.qcow2')},format=qcow2,if=virtio",
           "-nic", "user,model=virtio-net-pci", "-vga", "virtio",
           "-device", "qemu-xhci", "-device", "usb-tablet",
           "-monitor", f"unix:{esc(folder / 'monitor.sock')},server=on,wait=off",
           "-display", display, "-pidfile", str(folder / "qemu.pid")]
    if cfg["boot_iso"]:
        if not Path(cfg["iso"]).is_file():
            raise ValueError(f"ISO not found: {cfg['iso']}")
        cmd += ["-drive", f"file={esc(cfg['iso'])},media=cdrom,readonly=on", "-boot", "d"]
    return cmd


def start(name, display="gtk"):
    if is_running(name):
        raise RuntimeError("Already running.")
    log_path = vm_dir(name) / "qemu.log"
    with open(log_path, "w") as log:
        proc = subprocess.Popen(command(load(name), display), stdout=log, stderr=log,
                                start_new_session=True)
    try:
        proc.wait(timeout=1.5)
    except subprocess.TimeoutExpired:
        return proc
    raise RuntimeError(log_path.read_text().strip() or "QEMU exited immediately.")


def monitor(name, text):
    sock = socket.socket(socket.AF_UNIX)
    try:
        sock.settimeout(3)
        sock.connect(str(vm_dir(name) / "monitor.sock"))
        def read_to_prompt():
            seen = b""
            while b"(qemu) " not in seen:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                seen += chunk
        read_to_prompt()
        sock.sendall((text + "\n").encode())
        read_to_prompt()
    finally:
        sock.close()


def require_off(name):
    if is_running(name):
        raise RuntimeError("Shut the machine down first.")


def snapshot(name, flag, tag):
    require_off(name)
    qemu_img("snapshot", flag, tag, vm_dir(name) / "disk.qcow2")


def delete(name):
    require_off(name)
    shutil.rmtree(vm_dir(name))


class NewVM(simpledialog.Dialog):
    def body(self, master):
        self.vars = {}
        rows = [("Name", "nightjar"), ("RAM (MB)", "2048"), ("CPUs", "2"),
                ("Disk (GB)", "30"), ("Nightjar ISO", "")]
        for i, (label, default) in enumerate(rows):
            ttk.Label(master, text=label).grid(row=i, column=0, sticky="w", padx=4, pady=3)
            var = self.vars[label] = tk.StringVar(value=default)
            ttk.Entry(master, textvariable=var, width=36).grid(row=i, column=1, pady=3)
        ttk.Button(master, text="Browse", command=self.browse).grid(row=4, column=2, padx=4)

    def browse(self):
        path = filedialog.askopenfilename(parent=self, filetypes=[("ISO images", "*.iso"), ("All", "*")])
        if path:
            self.vars["Nightjar ISO"].set(path)

    def validate(self):
        v = {k: s.get().strip() for k, s in self.vars.items()}
        try:
            create(v["Name"], int(v["RAM (MB)"]), int(v["CPUs"]),
                   int(v["Disk (GB)"]), v["Nightjar ISO"])
            return True
        except Exception as e:
            messagebox.showerror("iBox", str(e), parent=self)
            return False


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("iBox — Nightjar VM Manager")
        self.geometry("820x420")
        bar = ttk.Frame(self, padding=6)
        bar.pack(fill="x")
        actions = [("New", self.new), ("Start", self.start), ("Shut down", self.shutdown),
                   ("Force off", self.force), ("Boot: ISO/Disk", self.toggle),
                   ("Snapshot", self.snap), ("Restore", self.restore), ("Delete", self.remove)]
        for text, fn in actions:
            ttk.Button(bar, text=text, command=fn).pack(side="left", padx=2)
        cols = ("state", "ram", "cpus", "boot")
        self.tree = ttk.Treeview(self, columns=cols, selectmode="browse")
        self.tree.heading("#0", text="Machine")
        for col, title in zip(cols, ("State", "RAM (MB)", "CPUs", "Boots from")):
            self.tree.heading(col, text=title)
            self.tree.column(col, width=130, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        self.procs = []
        self.tick()

    def refresh(self):
        names = list_vms()
        for gone in set(self.tree.get_children()) - set(names):
            self.tree.delete(gone)
        for name in names:
            cfg = load(name)
            values = ("Running" if is_running(name) else "Off", cfg["ram"], cfg["cpus"],
                      "ISO" if cfg["boot_iso"] else "Disk")
            if self.tree.exists(name):
                self.tree.item(name, values=values)
            else:
                self.tree.insert("", "end", iid=name, text=name, values=values)

    def tick(self):
        self.procs = [p for p in self.procs if p.poll() is None]
        self.refresh()
        self.after(2000, self.tick)

    def act(self, fn):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showinfo("iBox", "Select a machine first.")
        try:
            fn(sel[0])
        except Exception as e:
            messagebox.showerror("iBox", str(e))
        self.refresh()

    def new(self):
        NewVM(self, "New Nightjar machine")
        self.refresh()

    def start(self):
        self.act(lambda n: self.procs.append(start(n)))

    def shutdown(self):
        self.act(lambda n: monitor(n, "system_powerdown"))

    def force(self):
        self.act(lambda n: messagebox.askyesno("iBox", f"Cut power to {n}? Unsaved work is lost.")
                 and monitor(n, "quit"))

    def toggle(self):
        def flip(name):
            require_off(name)
            cfg = load(name)
            cfg["boot_iso"] = not cfg["boot_iso"]
            save(cfg)
        self.act(flip)

    def snap(self):
        def do(name):
            tag = simpledialog.askstring("iBox", "Snapshot name:")
            if tag:
                snapshot(name, "-c", tag)
                messagebox.showinfo("iBox", "Snapshot saved.")
        self.act(do)

    def restore(self):
        def do(name):
            require_off(name)
            listing = qemu_img("snapshot", "-l", vm_dir(name) / "disk.qcow2")
            if not listing.strip():
                return messagebox.showinfo("iBox", "No snapshots yet.")
            tag = simpledialog.askstring("iBox", f"{listing}\nName (TAG) to restore.\n"
                                         "Changes made since then are lost.")
            if tag:
                snapshot(name, "-a", tag)
        self.act(do)

    def remove(self):
        def do(name):
            require_off(name)
            if messagebox.askyesno("iBox", f"Permanently delete {name} and its disk?"):
                delete(name)
        self.act(do)


if __name__ == "__main__":
    if os.uname().machine != "x86_64":
        raise SystemExit("iBox currently supports x86-64 Linux hosts only.")
    missing = [tool for tool in ("qemu-system-x86_64", "qemu-img") if not shutil.which(tool)]
    HOME.mkdir(parents=True, exist_ok=True)
    app = App()
    if missing:
        messagebox.showerror("iBox", "Missing: " + ", ".join(missing) + "\nRun install.sh first.")
    app.mainloop()
