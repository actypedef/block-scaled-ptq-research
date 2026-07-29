# Kernel Co-Design

Treat quantization and representation kernels as first-class parts of the method. Fine-grained formats reduce numerical coupling but can increase scale traffic, packing work, launch count, and layout constraints.

## Write the Kernel Contract

Before coding, define:

- input/output shapes, dtypes, strides, layouts, and alignment;
- exact quantization, rounding, saturation, scale, and zero behavior;
- target GPU, architecture target, CUDA, compiler, and library revision;
- correctness oracle and tolerances;
- representative shape suite, including prefill/decode regimes and tails;
- baseline implementations;
- latency, throughput, bandwidth, or resource target;
- promotion criteria and benchmark commands.

## Account for the Entire Path

List every online component:

1. input reads and statistics;
2. normalization or smoothing;
3. selection, mask generation, or permutation;
4. quantization and block-scale generation;
5. packing, swizzling, or interleaving;
6. dense or sparse GEMM paths;
7. accumulation, reduction, and epilogue;
8. temporary buffers, launches, and synchronization.

Measure each component separately, then reconcile their sum with operator time. Unexplained gaps usually indicate hidden synchronization, allocation, dispatch, or framework overhead.

## Choose Fusion Boundaries

Fuse operations when they reuse the same input, eliminate a material intermediate, or remove a meaningful launch. Common candidates include:

- RMSNorm plus reorder plus quantization;
- selection or mask generation plus quantization;
- primary and residual preparation;
- scale generation plus packing;
- accumulation or correction in the GEMM epilogue.

Keep an unfused reference for correctness and attribution. Fusion is not automatically faster; verify register pressure, occupancy, redundant computation, and shape sensitivity.

## Optimize From Evidence

Use this candidate loop:

1. Establish a correct baseline and stable timing harness.
2. Profile the declared representative shapes.
3. Name the dominant bottleneck and the metric supporting it.
4. Propose one bounded change.
5. Run correctness before performance.
6. Compare multiple repetitions under the same environment.
7. Promote only if the predeclared criterion passes without regression elsewhere.

Do not infer the cause of a slowdown from elapsed time alone. Inspect memory traffic, achieved occupancy, tensor-core utilization, issue stalls, register use, shared memory, and launch behavior as applicable.

## Use External Kernel Skills

When available:

- Invoke KernelWiki to retrieve current Blackwell, CUTLASS, CuTe, layout, TMA, tensor-memory, sparse MMA, or block-scaled implementation evidence.
- Follow the kernel-design-agent basic workflow for task contracts, candidate planning, correctness, measurement, and promotion.
- Invoke the NCU reporting skill to run the profile-diagnose-plan loop and preserve profiler evidence.

Discover these skills in the active Codex environment or the checked-out `kernel-design-agents` repository. Do not assume a machine-specific path. Do not copy their architecture knowledge into this skill; query the maintained source when needed.

These tools propose and explain implementations. They do not replace measurements on the target SM100/SM120 GPU.

## Correctness Suite

Test:

- random inputs across magnitudes;
- all zeros, scale underflow, saturation, and non-finite policy;
- exact block boundaries and partial tails;
- aligned and minimally valid shapes;
- every supported layout and transpose mode;
- deterministic scale and packed-byte results;
- final output against the slow reference;
- repeated calls, streams, and workspace reuse where supported.

Report both elementwise tolerances and task-relevant error. A low aggregate error can hide incorrect block or scale indexing.
