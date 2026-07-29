#!/usr/bin/env python3
"""Validate a block-scaled PTQ experiment manifest and its evidence gates."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


PLACEHOLDERS = {"", "todo", "tbd", "unknown", "replace-me"}
CLAIM_SCOPES = {"accuracy", "single-kernel", "overhead", "e2e"}
BASELINE_CATEGORIES = {
    "full-precision",
    "format-matched-rtn",
    "representative-method",
    "closest-mechanism",
    "ablation",
}
EFFICIENCY_LEVELS = {
    "single-kernel",
    "overhead-breakdown",
    "operator",
    "model-e2e",
    "framework-e2e",
}
BLACKWELL_ARCHITECTURES = {"sm100", "sm100a", "sm120", "sm120a"}


def get_path(data: Dict[str, Any], dotted_path: str) -> Any:
    value: Any = data
    for part in dotted_path.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value


def is_placeholder(value: Any) -> bool:
    return isinstance(value, str) and value.strip().lower() in PLACEHOLDERS


def is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, (list, dict)) and not value:
        return True
    return False


def require_paths(data: Dict[str, Any], paths: Iterable[str], errors: List[str]) -> None:
    for path in paths:
        if is_missing(get_path(data, path)):
            errors.append("missing or placeholder value: %s" % path)


def find_placeholders(value: Any, path: str = "") -> Iterable[str]:
    if is_placeholder(value):
        yield path or "<root>"
    elif isinstance(value, dict):
        for key, child in value.items():
            child_path = "%s.%s" % (path, key) if path else key
            yield from find_placeholders(child, child_path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from find_placeholders(child, "%s[%d]" % (path, index))


def normalize_architecture(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    return value.lower().replace("sm_", "sm").replace("compute_", "sm").strip()


def normalized_strings(value: Any) -> List[str]:
    if not isinstance(value, list):
        return []
    return [item.strip().lower() for item in value if isinstance(item, str)]


def validate_manifest(data: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    require_paths(
        data,
        [
            "project.name",
            "project.research_question",
            "project.hypothesis",
            "project.claim_scopes",
            "method.formats",
            "method.offline_work",
            "method.online_work",
            "method.hardware_mapping",
            "environment.gpu",
            "environment.architecture",
            "environment.repository_revision",
            "evidence.correctness_command",
            "evidence.tolerances",
            "evidence.promotion_criteria",
            "evidence.raw_results",
            "evidence.report",
        ],
        errors,
    )

    placeholders = list(find_placeholders(data))
    for path in placeholders:
        errors.append("unresolved placeholder: %s" % path)

    scopes = set(normalized_strings(get_path(data, "project.claim_scopes")))
    unknown_scopes = scopes - CLAIM_SCOPES
    if unknown_scopes:
        errors.append("unsupported claim scope(s): %s" % ", ".join(sorted(unknown_scopes)))
    if not scopes:
        errors.append("project.claim_scopes must contain at least one supported scope")

    formats = normalized_strings(get_path(data, "method.formats"))
    if not formats:
        errors.append("method.formats must contain at least one format")

    tolerances = get_path(data, "evidence.tolerances")
    if isinstance(tolerances, dict):
        for key in ("atol", "rtol"):
            value = tolerances.get(key)
            if not isinstance(value, (int, float)) or value < 0:
                errors.append("evidence.tolerances.%s must be a non-negative number" % key)

    if "accuracy" in scopes:
        require_paths(
            data,
            [
                "accuracy.models",
                "accuracy.tasks",
                "accuracy.metrics",
                "accuracy.calibration.dataset",
                "accuracy.calibration.samples",
                "accuracy.calibration.sequence_length",
                "accuracy.calibration.seed",
                "accuracy.baselines",
                "evidence.accuracy_command",
            ],
            errors,
        )
        tasks = get_path(data, "accuracy.tasks")
        if isinstance(tasks, list):
            for index, task in enumerate(tasks):
                if not isinstance(task, dict) or is_missing(task.get("name")) or is_missing(task.get("reason")):
                    errors.append("accuracy.tasks[%d] requires name and reason" % index)

        baselines = get_path(data, "accuracy.baselines")
        categories = set()
        if isinstance(baselines, list):
            for index, baseline in enumerate(baselines):
                if not isinstance(baseline, dict):
                    errors.append("accuracy.baselines[%d] must be an object" % index)
                    continue
                category = str(baseline.get("category", "")).lower()
                if category not in BASELINE_CATEGORIES:
                    errors.append("accuracy.baselines[%d] has unsupported category" % index)
                else:
                    categories.add(category)
                if is_missing(baseline.get("name")):
                    errors.append("accuracy.baselines[%d] requires a name" % index)
        required_categories = {"full-precision", "format-matched-rtn", "representative-method"}
        missing_categories = required_categories - categories
        if missing_categories:
            errors.append(
                "accuracy baselines missing category role(s): %s"
                % ", ".join(sorted(missing_categories))
            )

    performance_scopes = scopes & {"single-kernel", "overhead", "e2e"}
    if performance_scopes:
        require_paths(
            data,
            [
                "environment.driver",
                "environment.cuda",
                "environment.compiler",
                "environment.cutlass_revision",
                "environment.build_target",
                "efficiency.levels",
                "efficiency.shapes",
                "efficiency.metrics",
                "efficiency.warmup",
                "efficiency.repetitions",
                "efficiency.timing_method",
                "evidence.performance_command",
            ],
            errors,
        )
        levels = set(normalized_strings(get_path(data, "efficiency.levels")))
        unknown_levels = levels - EFFICIENCY_LEVELS
        if unknown_levels:
            errors.append("unsupported efficiency level(s): %s" % ", ".join(sorted(unknown_levels)))
        if "single-kernel" in scopes and "single-kernel" not in levels:
            errors.append("single-kernel claim requires the single-kernel efficiency level")
        if "overhead" in scopes and "overhead-breakdown" not in levels:
            errors.append("overhead claim requires the overhead-breakdown efficiency level")
        if "e2e" in scopes and not ({"model-e2e", "framework-e2e"} & levels):
            errors.append("e2e claim requires model-e2e or framework-e2e measurement")

        warmup = get_path(data, "efficiency.warmup")
        repetitions = get_path(data, "efficiency.repetitions")
        if not isinstance(warmup, int) or warmup < 1:
            errors.append("efficiency.warmup must be a positive integer")
        if not isinstance(repetitions, int) or repetitions < 2:
            errors.append("efficiency.repetitions must be an integer of at least 2")

        native_block_scaled = any(fmt.startswith(("nvfp", "mxfp")) for fmt in formats)
        if native_block_scaled:
            architecture = normalize_architecture(get_path(data, "environment.architecture"))
            if architecture not in BLACKWELL_ARCHITECTURES:
                errors.append(
                    "native NVFP/MXFP performance claim requires a declared SM100/SM120 architecture"
                )
            build_target = normalize_architecture(get_path(data, "environment.build_target"))
            if build_target not in BLACKWELL_ARCHITECTURES:
                errors.append("environment.build_target must declare sm100[a] or sm120[a]")

    if scopes & {"single-kernel", "overhead"}:
        require_paths(data, ["evidence.profile_command"], errors)

    levels = set(normalized_strings(get_path(data, "efficiency.levels")))
    if "framework-e2e" in levels:
        require_paths(
            data,
            [
                "environment.framework",
                "environment.framework_revision",
                "efficiency.framework_workload.engine",
                "efficiency.framework_workload.input_distribution",
                "efficiency.framework_workload.output_distribution",
                "efficiency.framework_workload.concurrency",
            ],
            errors,
        )

    return sorted(set(errors))


def valid_self_test_manifest() -> Dict[str, Any]:
    return {
        "project": {
            "name": "example",
            "research_question": "Does the representation improve accuracy without adding GEMMs?",
            "hypothesis": "Residual augmentation preserves critical-channel information.",
            "claim_scopes": ["accuracy", "single-kernel", "overhead", "e2e"],
        },
        "method": {
            "formats": ["NVFP4"],
            "offline_work": ["select channels"],
            "online_work": ["fused quantization"],
            "hardware_mapping": ["one augmented NVFP4 GEMM"],
        },
        "environment": {
            "gpu": "Example Blackwell GPU",
            "architecture": "sm120",
            "driver": "example",
            "cuda": "example",
            "compiler": "example",
            "cutlass_revision": "example",
            "framework": "vLLM",
            "framework_revision": "example",
            "repository_revision": "example",
            "build_target": "sm120a",
        },
        "accuracy": {
            "models": ["example-model"],
            "tasks": [{"name": "example-task", "reason": "tests the hypothesis"}],
            "metrics": ["accuracy"],
            "calibration": {"dataset": "example", "samples": 128, "sequence_length": 2048, "seed": 0},
            "baselines": [
                {"name": "BF16", "category": "full-precision"},
                {"name": "NVFP4 RTN", "category": "format-matched-rtn"},
                {"name": "representative", "category": "representative-method"},
            ],
        },
        "efficiency": {
            "levels": ["single-kernel", "overhead-breakdown", "model-e2e", "framework-e2e"],
            "shapes": ["m=1,n=4096,k=4096"],
            "metrics": ["latency_us"],
            "warmup": 10,
            "repetitions": 50,
            "timing_method": "CUDA events with synchronization",
            "framework_workload": {
                "engine": "vLLM",
                "input_distribution": "fixed 1024 tokens",
                "output_distribution": "fixed 128 tokens",
                "concurrency": "1,8,32",
            },
        },
        "evidence": {
            "correctness_command": "pytest tests/test_correctness.py",
            "accuracy_command": "python evaluate.py",
            "performance_command": "python benchmark.py",
            "profile_command": "ncu --set full ./benchmark",
            "tolerances": {"atol": 0.001, "rtol": 0.001},
            "promotion_criteria": ["no correctness failures"],
            "raw_results": "results/raw.csv",
            "report": "results/report.md",
        },
    }


def run_self_test() -> int:
    valid_errors = validate_manifest(valid_self_test_manifest())
    if valid_errors:
        print("self-test failed: valid manifest was rejected", file=sys.stderr)
        for error in valid_errors:
            print("- " + error, file=sys.stderr)
        return 1
    invalid = valid_self_test_manifest()
    invalid["environment"]["architecture"] = "sm90"
    invalid["accuracy"]["baselines"] = []
    if not validate_manifest(invalid):
        print("self-test failed: invalid manifest was accepted", file=sys.stderr)
        return 1
    print("self-test passed")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", nargs="?", type=Path, help="JSON manifest to validate.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in validator tests.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.self_test:
        return run_self_test()
    if args.manifest is None:
        print("error: provide a manifest path or --self-test", file=sys.stderr)
        return 2
    try:
        data = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print("error: could not read manifest: %s" % error, file=sys.stderr)
        return 2
    if not isinstance(data, dict):
        print("error: manifest root must be a JSON object", file=sys.stderr)
        return 2

    errors = validate_manifest(data)
    if errors:
        print("manifest validation failed with %d issue(s):" % len(errors), file=sys.stderr)
        for error in errors:
            print("- " + error, file=sys.stderr)
        return 1
    print("manifest validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
