"""Unit tests for iBox VM safety and QEMU command construction."""
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).with_name("ibox.py")
spec = importlib.util.spec_from_file_location("ibox", SOURCE)
ibox = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ibox)


class IBoxTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name) / "vms"
        self.home.mkdir()
        self.home_patch = patch.object(ibox, "HOME", self.home)
        self.home_patch.start()

    def tearDown(self):
        self.home_patch.stop()
        self.temp.cleanup()

    def test_vm_names_reject_path_traversal(self):
        with self.assertRaises(ValueError):
            ibox.vm_dir("../outside")
        with self.assertRaises(ValueError):
            ibox.vm_dir("name with spaces")

    def test_create_persists_vm_configuration(self):
        iso = Path(self.temp.name) / "nightjar.iso"
        iso.write_bytes(b"test iso placeholder")
        with patch.object(ibox, "qemu_img") as image:
            ibox.create("nightjar", 2048, 2, 30, str(iso))
        image.assert_called_once()
        cfg = ibox.load("nightjar")
        self.assertEqual(cfg["ram"], 2048)
        self.assertEqual(cfg["cpus"], 2)
        self.assertTrue(cfg["boot_iso"])
        self.assertTrue((self.home / "nightjar" / "disk.qcow2").parent.exists())

    def test_qemu_command_uses_user_nat_and_safe_disk_format(self):
        iso = Path(self.temp.name) / "nightjar.iso"
        iso.write_bytes(b"test")
        folder = self.home / "nightjar"
        folder.mkdir()
        cfg = {"name": "nightjar", "ram": 2048, "cpus": 2,
               "iso": str(iso), "boot_iso": True}
        with patch.object(ibox.os, "access", return_value=False):
            cmd = ibox.command(cfg)
        self.assertIn("tcg", cmd)
        self.assertIn("-nic", cmd)
        self.assertIn("user,model=virtio-net-pci", cmd)
        self.assertTrue(any("format=qcow2" in arg for arg in cmd))
        self.assertIn("-boot", cmd)
        self.assertIn("d", cmd)

    def test_delete_refuses_running_machine(self):
        folder = self.home / "nightjar"
        folder.mkdir()
        with patch.object(ibox, "is_running", return_value=True):
            with self.assertRaises(RuntimeError):
                ibox.delete("nightjar")
        self.assertTrue(folder.exists())


if __name__ == "__main__":
    unittest.main()
