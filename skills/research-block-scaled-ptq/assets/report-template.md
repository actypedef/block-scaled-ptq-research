# Block-Scaled PTQ Evidence Report

## Claim and Verdict

- Research question:
- Tested hypothesis:
- Claim scope:
- Verdict: supported / partially supported / rejected / blocked
- One-sentence evidence summary:

## Reproducibility Record

- Repository and revision:
- Model revisions:
- GPU and compute capability:
- Driver, CUDA, compiler, and library revisions:
- Framework and revision:
- Build target and flags:
- Environment snapshot:
- Experiment manifest:
- Raw result locations:

## Format and Method Contract

- Element and scale formats:
- Block shape and scale policy:
- Layout and MMA contract:
- Offline work:
- Online work:
- GEMM and accumulation path:
- Metadata and storage overhead:

## Correctness

- Reference implementation:
- Shape and boundary coverage:
- Tolerances:
- Packed-layout checks:
- Result:

## Accuracy

### Protocol

- Calibration:
- Models:
- Tasks and selection rationale:
- Baselines:
- Metrics:

### Results

| Model | Task | Method | Metric | Result | Evidence label |
| --- | --- | --- | --- | ---: | --- |
| | | | | | |

### Ablations

| Ablation | Mechanism tested | Accuracy result | Systems result | Interpretation |
| --- | --- | ---: | ---: | --- |
| | | | | |

## Efficiency

### Single Kernels

| Shape | Kernel | Baseline | Latency | Throughput | Speedup | Notes |
| --- | --- | --- | ---: | ---: | ---: | --- |
| | | | | | | |

### Overhead Breakdown

| Component | Baseline time | Method time | Share of operator | Explanation |
| --- | ---: | ---: | ---: | --- |
| Quantize | | | | |
| Reorder / select / mask | | | | |
| Pack / scale | | | | |
| GEMM path(s) | | | | |
| Reduction / epilogue | | | | |
| Launch / synchronization / other | | | | |

Reconciled operator time:

### Model and Framework End to End

| Workload | Framework | Method | Latency | Throughput | Memory | Accuracy link |
| --- | --- | --- | ---: | ---: | ---: | --- |
| | | | | | | |

## Profiles and Bottlenecks

- Dominant measured bottleneck:
- Supporting profiler metrics:
- Candidate changes tested:
- Promoted kernel decision:
- Shape sensitivity:

## Negative Results

| Alternative | Expected effect | Observed result | Why rejected | Reusable lesson |
| --- | --- | --- | --- | --- |
| | | | | |

## Claim Audit

| Claim | Direct evidence | Evidence label | Limitation |
| --- | --- | --- | --- |
| | | measured / simulated / quoted / estimated / missing | |

## Conclusion and Next Decision

- Supported conclusion:
- Unsupported or deferred claims:
- Remaining risk:
- Next deciding experiment:
