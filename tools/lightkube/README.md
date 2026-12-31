# LightKube integration for Nightjar OS

LightKube is an optional Python client for the Kubernetes API. Nightjar includes a small **read-only cluster inventory** utility built on it.

## Why it is included

- Gives Nightjar operators a Python-native way to inspect an existing Kubernetes or OKD cluster.
- Provides typed Kubernetes resource models and a small dependency footprint.
- Offers a safe first integration: the included inventory script only lists Nodes and Namespaces.
- Complements Emberdeck: Emberdeck is the single-node OKD lab/edge setup; LightKube is a client-side tool for inspecting a cluster after it exists.

LightKube does **not** install Kubernetes/OKD, provision infrastructure, or replace kubectl/oc. It does not make a cluster production-ready.

## Requirements

- Python 3.10 or newer.
- Network access to the Kubernetes API server.
- A valid kubeconfig or in-cluster service-account configuration.
- An account with read-only permission to list Nodes and Namespaces.

## Install in an isolated virtual environment

From the Nightjar repository root:

```bash
python3 -m venv .venv-lightkube
. .venv-lightkube/bin/activate
python -m pip install --upgrade pip
python -m pip install -r tools/lightkube/requirements.txt
```

This keeps the optional dependency separate from the system Python environment.

## Connect to a cluster

LightKube uses the standard Kubernetes configuration discovery order: in-cluster configuration, `KUBECONFIG`, then `~/.kube/config`.

For a specific kubeconfig:

```bash
export KUBECONFIG="$HOME/.kube/config"
kubectl config current-context
```

Check the active context before running inventory. Never copy production credentials into the repository or commit kubeconfig files.

## Run a read-only inventory

```bash
python tools/lightkube/cluster_inventory.py
```

Write the JSON report to a file:

```bash
python tools/lightkube/cluster_inventory.py --output nightjar-cluster-inventory.json
```

The report contains the collection timestamp, Node names, Namespace names, and counts. It does not collect Secrets, Pod environment variables, application data, or credential material.

## Least-privilege RBAC

The inventory requires only `list` on the cluster-scoped `nodes` resource and `list` on `namespaces`. An example read-only ClusterRole is:

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: nightjar-inventory-reader
rules:
  - apiGroups: [""]
    resources: ["nodes", "namespaces"]
    verbs: ["list"]
```

Bind this role to a dedicated user or service account using your cluster's normal identity process. Review your organization's access policy before creating RBAC objects; this repository does not apply the manifest automatically.

## Troubleshooting

- **Connection refused / timeout:** confirm VPN/network access and the API server endpoint.
- **Unauthorized:** refresh or repair the kubeconfig identity.
- **Forbidden:** ask a cluster administrator to grant only the required `list` permissions.
- **Wrong cluster:** inspect `kubectl config current-context` and explicitly set `KUBECONFIG`.

## Security boundary

The inventory helper is read-only by design. LightKube itself can also create, patch, replace, and delete Kubernetes resources; do not interpret the presence of the library as permission to make changes. Any future write-capable Nightjar feature must have a separate design review, explicit operator confirmation, scoped RBAC, audit logging, and tests.

Upstream project: https://github.com/canonical/lightkube  
Documentation: https://lightkube.readthedocs.io/en/stable/
