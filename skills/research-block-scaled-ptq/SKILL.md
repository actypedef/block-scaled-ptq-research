---
name: research-block-scaled-ptq
description: Design, implement, and evaluate post-training quantization research for block-scaled formats. Use for NVFP4, MXFP4, MXFP6, or MXFP8 studies involving accuracy hypotheses, outlier handling, mixed precision, residual compensation, sparse-dense decomposition, quantization/reorder/fusion/GEMM kernels, SM100 or SM120 hardware, and single-kernel, overhead-breakdown, or vLLM/SGLang end-to-end benchmarks.
---

# Block-Scaled PTQ Research

Turn a quantization idea into an evidence-backed research result by treating the numerical method, hardware representation, kernels, and evaluation protocol as one design problem.

## Start With a Research Contract

Before editing algorithm or kernel code, write a research brief from `assets/research-brief-template.md`. Resolve these items:

1. State one falsifiable research question and the expected mechanism.
2. Define the target format as a complete contract: element type, block size, scale type, tensor scale, layout, MMA primitive, and supported architecture.
3. Separate offline transformations from online inference work.
4. Declare the intended claim scope: accuracy, single-kernel performance, overhead reduction, end-to-end performance, or a combination.
5. Specify correctness commands, benchmark commands, and promotion criteria before implementation.

Reject an underspecified task. Do not compare methods until the format and measurement contracts are explicit.

## Route the Task

Load only the references needed for the current task:

- Read `references/research-playbook.md` for a full research project or an unclear idea.
- Read `references/format-contracts.md` before choosing or comparing block-scaled formats.
- Read `references/algorithm-design.md` for error analysis and PTQ method design.
- Read `references/kernel-co-design.md` for quantization, reorder, fusion, layout, GEMM, or profiling work.
- Read `references/evaluation-protocol.md` before selecting tasks, baselines, hardware, or performance metrics.
- Read `references/experiment-schema.md` when creating experiment manifests or aggregating results.
- Read `references/case-studies.md` when using MicroMix, ARCQuant, or SharQ as design precedents.

## Execute the Research Loop

### 1. Establish the format and hardware boundary

Verify the current format definition and toolchain support from primary sources. Record the GPU model, compute capability, CUDA, compiler, CUTLASS or library revision, framework revision, clocks/power policy when controlled, and build architecture. Treat SM100/SM120 support as an experimental precondition for native NVFP/MXFP performance claims, not as an incidental setup detail.

Run `scripts/inspect_environment.py` to capture an initial machine-readable environment snapshot. Supplement missing fields manually.

### 2. Reproduce the simplest valid baseline

Implement or locate a format-matched round-to-nearest path before adding the research mechanism. Verify:

- dequantized numerical behavior against a reference implementation;
- packed layout and scale indexing against the consuming kernel;
- representative and adversarial shapes, including tails and alignment boundaries;
- deterministic accuracy and performance commands.

Do not use a fake-quantization-only result as evidence for a deployable efficiency claim.

### 3. Attribute the error

Measure where quantization error comes from rather than assuming that all outliers are equivalent. Compare channels, tokens, layers, blocks, weights, activations, scale error, clipping error, and structural constraints. Use ablations to isolate the dominant failure mode.

Convert the observation into a representation hypothesis. Prefer mechanisms that can be expressed using native or efficiently composable hardware operations.

### 4. Design algorithm and mapping together

For every algorithmic operation, name its runtime realization:

- offline reorder, duplication, mask construction, or scale preparation;
- online statistics, permutation, quantization, packing, or residual construction;
- GEMM count, GEMM type, accumulation path, and output reduction;
- metadata reads, temporary buffers, launches, and synchronization.

Count total online work. A method that improves reconstruction but adds an unmeasured quantizer, reorder, reduction, or extra GEMM has not completed the design.

### 5. Prototype numerical validity

Use the smallest model and task set that can falsify the hypothesis quickly. Include the full-precision reference, format-matched RTN, and the strongest relevant ablations. Freeze the algorithmic contract before deep kernel tuning unless profiling disproves its viability.

### 6. Implement the kernel path

Start from a task contract and a correctness oracle. Optimize the largest measured bottleneck first. Fuse online transformations when they share input reads or eliminate material launches, but preserve an unfused reference path.

Use architecture-specific support when available:

- Query KernelWiki for current implementation patterns and source evidence.
- Use the kernel-design-agent workflow to generate and evaluate bounded kernel candidates.
- Use the NCU reporting skill for profile-driven diagnosis.

Treat those tools as design aids. Only measurements on the declared target hardware count as performance evidence.

### 7. Evaluate in layers

Measure all layers required by the claim:

1. Primitive correctness and quantization error.
2. Single-kernel latency, bandwidth, throughput, occupancy, and resource use.
3. Overhead breakdown for quantize, reorder, pack, scale, mask, GEMM, reduction, launch, and synchronization work.
4. Operator or layer latency at representative shapes.
5. Model end-to-end latency, throughput, memory, and accuracy.
6. Framework end-to-end behavior in the target vLLM or SGLang integration when deployment efficiency is claimed.

Use `references/evaluation-protocol.md` to choose tasks and representative baselines. Match software revisions, request distributions, batch/sequence regimes, warmup, repetitions, synchronization, and numerical contracts across methods.

### 8. Run ablations and negative tests

Remove each claimed contribution independently. Test failed or simpler alternatives when they clarify why the final representation is necessary. Include format, block size, selected budget, scale policy, fusion boundary, layout, and shape sensitivity where relevant.

### 9. Record and decide

Create a filled experiment manifest from `assets/experiment-manifest-template.json`. Validate it with:

```bash
python3 scripts/validate_experiment.py path/to/experiment.json
```

Store benchmark rows using the schema in `references/experiment-schema.md`, then aggregate them with:

```bash
python3 scripts/aggregate_benchmarks.py raw-results.csv --output summary.csv
```

Promote a result only when it passes the predeclared correctness, accuracy, performance, and reproducibility gates. Preserve negative results that change the design decision.

## Enforce Evidence Gates

Do not make a claim when its evidence level is missing:

- An accuracy claim requires representative tasks, relevant baselines, calibration disclosure, and ablations.
- A kernel claim requires target-hardware measurements, correctness checks, representative shapes, and controlled timing.
- An overhead claim requires a reconciled breakdown whose components explain end-to-end operator time.
- An end-to-end claim requires a real framework path and workload, not a projected sum of microbenchmarks.
- A portability claim requires separate builds and measurements for every named architecture.

Report unsupported, simulated, or estimated results explicitly. Never silently substitute fake quantization, a different GPU architecture, or a different format implementation.

## Produce Research Artifacts

Use the supplied assets as starting points:

- `assets/research-brief-template.md` for the hypothesis and design contract.
- `assets/experiment-manifest-template.json` for a reproducible experiment specification.
- `assets/report-template.md` for the final evidence report.

Keep decisions traceable from observation to mechanism, hardware mapping, experiment, and conclusion. Distinguish measured facts, external facts, and current hypotheses.
