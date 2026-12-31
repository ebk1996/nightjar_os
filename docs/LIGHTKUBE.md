# Nightjar OS: LightKube operator guide

## What it is

LightKube is a Python Kubernetes API client. Nightjar's integration provides an optional command-line inventory report for an existing Kubernetes or OKD cluster.

Use it when you want a small, scriptable inventory of cluster Nodes and Namespaces from a Nightjar workstation or administration host.

## Where it fits in the NOVA systems stack

1. **Nightjar OS** is the operator workstation and environment.
2. **iBox** lets you test Nightjar in a local QEMU/KVM virtual machine.
3. **Ember Linux** is the separate server/operations OS.
4. **Emberdeck** provides a single-node OKD lab/edge installation path.
5. **LightKube** is a client library used after a Kubernetes-compatible API is available.

These are complementary tools, not interchangeable products. LightKube does not provision the VM, install Emberdeck, or create a cluster.

## Quick start

```bash
python3 -m venv .venv-lightkube
. .venv-lightkube/bin/activate
python -m pip install -r tools/lightkube/requirements.txt
export KUBECONFIG="$HOME/.kube/config"
kubectl config current-context
python tools/lightkube/cluster_inventory.py --output cluster-inventory.json
```

See [tools/lightkube/README.md](../tools/lightkube/README.md) for full requirements, RBAC, and troubleshooting.

## Why start with read-only inventory?

It confirms that the client can authenticate and reach the API without changing cluster state. The helper uses only list operations for Nodes and Namespaces. It does not read Secrets or workload payloads.

## Permissions

Grant only `list` on core `nodes` and `namespaces` for this utility. Do not use a cluster-admin kubeconfig merely to run inventory. The included RBAC example is documentation only and is not automatically applied.

## Limitations

- Requires a pre-existing, reachable Kubernetes-compatible API.
- Does not install, configure, upgrade, or repair a cluster.
- Does not provision cloud or local virtual machines.
- The current helper is inventory-only; it is not a general cluster management console.
- Python 3.10+ is required by this optional integration.

## Upstream references

- [LightKube documentation](https://lightkube.readthedocs.io/en/stable/)
- [Canonical LightKube source](https://github.com/canonical/lightkube)
