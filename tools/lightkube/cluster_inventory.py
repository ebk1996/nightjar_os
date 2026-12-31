#!/usr/bin/env python3
"""Create a read-only inventory of Kubernetes Nodes and Namespaces."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from lightkube import ApiError, Client
from lightkube.resources.core_v1 import Namespace, Node


def build_inventory() -> dict[str, object]:
    """Query only list operations for Nodes and Namespaces."""
    with Client() as client:
        nodes = list(client.list(Node))
        namespaces = list(client.list(Namespace))

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "read_only": True,
        "node_count": len(nodes),
        "namespace_count": len(namespaces),
        "nodes": [
            {"name": item.metadata.name}
            for item in nodes
            if item.metadata and item.metadata.name
        ],
        "namespaces": [
            {"name": item.metadata.name}
            for item in namespaces
            if item.metadata and item.metadata.name
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        help="Write the JSON inventory to this path (default: stdout)",
    )
    args = parser.parse_args()

    try:
        report = json.dumps(build_inventory(), indent=2) + "\n"
        if args.output:
            args.output.write_text(report, encoding="utf-8")
        else:
            sys.stdout.write(report)
    except (ApiError, OSError, ValueError) as exc:
        print(f"nightjar-lightkube: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
