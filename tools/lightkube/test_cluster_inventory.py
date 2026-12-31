"""Mock-based tests for Nightjar's read-only LightKube inventory."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent))
import cluster_inventory


class FakeClient:
    def __init__(self):
        self.calls = []

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def list(self, resource):
        self.calls.append(resource)
        if resource is cluster_inventory.Node:
            return [SimpleNamespace(metadata=SimpleNamespace(name="node-a"))]
        if resource is cluster_inventory.Namespace:
            return [
                SimpleNamespace(metadata=SimpleNamespace(name="default")),
                SimpleNamespace(metadata=SimpleNamespace(name="kube-system")),
            ]
        raise AssertionError("Unexpected Kubernetes resource queried")


class InventoryTests(unittest.TestCase):
    def test_only_lists_nodes_and_namespaces(self):
        fake = FakeClient()
        with patch.object(cluster_inventory, "Client", return_value=fake):
            report = cluster_inventory.build_inventory()
        self.assertEqual(fake.calls, [cluster_inventory.Node, cluster_inventory.Namespace])
        self.assertTrue(report["read_only"])
        self.assertEqual(report["node_count"], 1)
        self.assertEqual(report["namespace_count"], 2)
        self.assertEqual(report["nodes"], [{"name": "node-a"}])
        self.assertEqual(
            report["namespaces"],
            [{"name": "default"}, {"name": "kube-system"}],
        )
        self.assertIn("generated_at", report)

    def test_does_not_emit_resources_without_names(self):
        fake = FakeClient()
        fake.list = lambda resource: [
            SimpleNamespace(metadata=SimpleNamespace(name=None))
        ]
        with patch.object(cluster_inventory, "Client", return_value=fake):
            report = cluster_inventory.build_inventory()
        self.assertEqual(report["nodes"], [])
        self.assertEqual(report["namespaces"], [])


if __name__ == "__main__":
    unittest.main()
