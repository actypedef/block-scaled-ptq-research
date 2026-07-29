# Block-Scaled PTQ Research Brief

## Decision Summary

- Project:
- Owner:
- Date:
- Repository and revision:
- Current decision: investigate / implement / promote / reject

## Research Question

- Falsifiable question:
- Hypothesis:
- Expected numerical mechanism:
- Expected systems mechanism:
- Result that would reject the hypothesis:

## Claim Scope

- Accuracy claim:
- Single-kernel claim:
- Overhead claim:
- End-to-end claim:
- Portability claim:
- Explicit non-claims:

## Format Contract

- Weight element format:
- Activation element format:
- Block shape and axis:
- Block scale type and encoding:
- Tensor scale policy:
- Rounding, saturation, and zero behavior:
- Packed layout, swizzle, alignment, and padding:
- MMA primitive and accumulator:
- Target GPU and compute capability:
- Required CUDA/compiler/library versions:
- Primary specification sources:

## Error Observation

- Format-matched RTN result:
- Dominant degradation:
- Localization by model/layer/tensor/channel/token/block:
- Supporting measurement:
- Alternative explanations:
- Fastest falsification experiment:

## Proposed Representation

- Mathematical definition:
- Physical tensors and metadata:
- Offline transformations:
- Online transformations:
- GEMM path(s):
- Accumulation/reduction path:
- Storage overhead:
- Expected runtime overhead:

## Kernel Contract

- Inputs, outputs, shapes, dtypes, and layouts:
- Reference implementation:
- Correctness tolerances:
- Representative shape suite:
- Baseline kernels:
- Performance metrics:
- Target and promotion threshold:
- Build command:
- Correctness command:
- Benchmark command:
- Profile command:

## Accuracy Protocol

- Models and revisions:
- Calibration dataset, samples, sequence length, and seed:
- Tasks and why each is selected:
- Metrics:
- Full-precision baseline:
- Format-matched RTN baseline:
- Representative method baselines:
- Closest mechanism baselines:
- Required ablations:

## Efficiency Protocol

- GPU and software environment:
- Single kernels:
- Overhead breakdown components:
- Operator/layer shapes:
- Model workloads:
- vLLM/SGLang integration and revision:
- Serving workload distribution:
- Warmup, repetitions, synchronization, and timing method:
- Memory accounting:

## Risks and Dependencies

- Hardware availability:
- Toolchain support:
- Framework integration:
- Accuracy risk:
- Performance risk:
- Reproducibility risk:

## Promotion Criteria

- Correctness gate:
- Accuracy gate:
- Single-kernel gate:
- Overhead gate:
- End-to-end gate:
- Reproducibility gate:

## Decision Log

| Date | Observation | Alternatives | Deciding experiment | Result | Decision |
| --- | --- | --- | --- | --- | --- |
| | | | | | |
