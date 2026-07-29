#!/usr/bin/env python3
"""Capture a reproducible environment snapshot for PTQ experiments."""

import argparse
import json
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


def run_command(command: List[str], cwd: Optional[Path] = None) -> Dict[str, Any]:
    executable = shutil.which(command[0])
    if executable is None:
        return {"available": False, "command": command}

    try:
        result = subprocess.run(
            command,
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as error:
        return {"available": True, "command": command, "error": str(error)}

    payload: Dict[str, Any] = {
        "available": True,
        "command": command,
        "returncode": result.returncode,
    }
    if result.stdout.strip():
        payload["stdout"] = result.stdout.strip()
    if result.stderr.strip():
        payload["stderr"] = result.stderr.strip()
    return payload


def inspect_repository(repo: Path) -> Dict[str, Any]:
    revision = run_command(["git", "-C", str(repo), "rev-parse", "HEAD"])
    status = run_command(["git", "-C", str(repo), "status", "--porcelain"])
    return {
        "path": str(repo.resolve()),
        "revision": revision.get("stdout"),
        "dirty": bool(status.get("stdout")),
        "git_revision_probe": revision if revision.get("returncode") else None,
        "git_status_probe": status if status.get("returncode") else None,
    }


def inspect_nvidia_smi() -> Dict[str, Any]:
    fields = [
        "index",
        "name",
        "compute_cap",
        "driver_version",
        "memory.total",
        "pstate",
        "clocks.current.sm",
        "power.limit",
    ]
    query = run_command(
        [
            "nvidia-smi",
            "--query-gpu=" + ",".join(fields),
            "--format=csv,noheader,nounits",
        ]
    )
    if query.get("returncode") != 0 or not query.get("stdout"):
        return {"probe": query, "gpus": []}

    gpus = []
    for line in query["stdout"].splitlines():
        values = [value.strip() for value in line.split(",")]
        if len(values) != len(fields):
            continue
        gpus.append(dict(zip(fields, values)))
    return {"probe": {"available": True, "returncode": 0}, "gpus": gpus}


def inspect_torch() -> Dict[str, Any]:
    try:
        import torch  # type: ignore
    except Exception as error:  # Import failures can include missing shared libraries.
        return {"available": False, "error": str(error)}

    result: Dict[str, Any] = {
        "available": True,
        "version": torch.__version__,
        "cuda_build": getattr(torch.version, "cuda", None),
        "cuda_available": torch.cuda.is_available(),
    }
    if not torch.cuda.is_available():
        return result

    devices = []
    for index in range(torch.cuda.device_count()):
        properties = torch.cuda.get_device_properties(index)
        devices.append(
            {
                "index": index,
                "name": properties.name,
                "compute_capability": "%d.%d" % (properties.major, properties.minor),
                "architecture": "sm%d%d" % (properties.major, properties.minor),
                "total_memory_bytes": properties.total_memory,
                "multi_processor_count": properties.multi_processor_count,
            }
        )
    result["devices"] = devices
    return result


def collect(repo: Path) -> Dict[str, Any]:
    return {
        "schema_version": 1,
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "host": {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "python": sys.version.replace("\n", " "),
            "python_executable": sys.executable,
        },
        "repository": inspect_repository(repo),
        "nvcc": run_command(["nvcc", "--version"]),
        "nvidia_smi": inspect_nvidia_smi(),
        "torch": inspect_torch(),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path.cwd(),
        help="Repository whose revision should be recorded (default: current directory).",
    )
    parser.add_argument("--output", type=Path, help="Write JSON to this path instead of stdout.")
    parser.add_argument("--compact", action="store_true", help="Emit compact JSON.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    data = collect(args.repo)
    rendered = json.dumps(
        data,
        indent=None if args.compact else 2,
        sort_keys=True,
    ) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
