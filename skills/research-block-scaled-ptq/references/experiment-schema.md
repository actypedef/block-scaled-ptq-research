# Experiment Schema

Use `assets/experiment-manifest-template.json` as the machine-readable contract for one coherent experiment series.

## Manifest Sections

`project` defines the name, falsifiable research question, hypothesis, and claim scopes. Supported claim scopes are `accuracy`, `single-kernel`, `overhead`, and `e2e`.

`method` records target formats, offline work, online work, and the concrete hardware mapping. Describe actual representations and GEMM paths.

`environment` records the GPU architecture, software stack, framework, repository revision, and build target. Use `scripts/inspect_environment.py` as a starting point.

`accuracy` records models, tasks, calibration protocol, metrics, and baseline roles. Baseline categories use `full-precision`, `format-matched-rtn`, `representative-method`, `closest-mechanism`, or `ablation`.

`efficiency` records measurement levels, shape suites, metrics, warmup, repetitions, and framework workload. Use `single-kernel`, `overhead-breakdown`, `operator`, `model-e2e`, and `framework-e2e` as level names.

`evidence` records executable commands, numerical tolerances, promotion criteria, and output locations.

Validate a filled manifest:

```bash
python3 scripts/validate_experiment.py experiment.json
```

The validator checks structural completeness and high-value research gates. It does not prove that a baseline is fair or a result is correct.

## Raw Benchmark CSV

Store one timing or throughput observation per row with this header:

```text
method,level,gpu,architecture,dtype,shape,metric,value,unit,run
```

Rules:

- `method`: stable implementation identifier, including important configuration.
- `level`: measurement level such as `single-kernel` or `framework-e2e`.
- `gpu`: exact product name.
- `architecture`: normalized target such as `sm120a` or `sm100a`.
- `dtype`: complete format pair or path, not an ambiguous `fp4` label.
- `shape`: stable shape or workload identifier.
- `metric`: one metric per row, such as `latency_us`, `tokens_per_second`, or `memory_gib`.
- `value`: finite numeric observation.
- `unit`: explicit unit consistent within a group.
- `run`: repetition or process-run identifier.

Aggregate raw observations:

```bash
python3 scripts/aggregate_benchmarks.py raw.csv --output summary.csv
```

The summary groups all identity fields, then emits count, mean, sample standard deviation, minimum, median, and maximum.

## Evidence Labels

Label every result as one of:

- `measured`: produced by the declared implementation on the declared hardware;
- `simulated`: numerical or functional simulation without the target native path;
- `quoted`: taken from another source with citation and conditions;
- `estimated`: derived analytically or projected;
- `missing`: required but not yet collected.

Never merge different evidence labels into one aggregate.
