# Format Contracts

A format name is not a sufficient experimental specification. Record every field below and verify current details against primary vendor documentation and the exact library revision in use.

## Required Fields

| Field | Questions to resolve |
| --- | --- |
| Element format | What values, NaN/Inf behavior, saturation, and rounding rules apply? |
| Block shape | Which axis is grouped and how many elements share a scale? |
| Block scale | What datatype, encoding, range, and layout are used? |
| Tensor scale | Is there an outer scale, how is it computed, and where is it applied? |
| Granularity | Are weights and activations symmetric in their scaling contract? |
| Packed layout | What byte order, swizzle, alignment, and padding does the consumer expect? |
| MMA contract | Which operand layouts and accumulator type are accepted? |
| Architecture | Which compute capability and architecture-specific compilation target are required? |
| Software support | Which CUDA, compiler, CUTLASS, framework, and commit implement the path? |

## Common Research Targets

Use these as orientation, not as a substitute for current specifications:

- NVFP4 commonly combines FP4 E2M1 values with fine-grained FP8 E4M3 block scales and an outer tensor scale. A frequently studied group size is 16.
- MXFP4, MXFP6, and MXFP8 commonly use power-of-two E8M0 block scales. A frequently studied group size is 32.
- Native block-scaled MMA paths on Blackwell-class GPUs may require architecture-specific targets such as `sm_100a` or `sm_120a` and library-specific layouts.

Toolchain support changes. Record the verified contract rather than relying on these summaries.

## Comparison Rules

When comparing formats:

1. Match effective quantization scope: weights-only, weight-activation, KV cache, or a combination.
2. Report element bits, scale storage, masks, indices, duplicated values, padding, and any higher-precision side path.
3. Match calibration data and optimization budget where possible.
4. Separate storage compression from arithmetic throughput.
5. Identify whether execution uses native MMA, emulation, conversion to another type, or multiple GEMMs.
6. Include quantization and layout-conversion cost in runtime claims.

## Layout Is Part of the Method

Specify the logical and physical layout together. A numerically equivalent tensor may not be a valid kernel operand. Test:

- scale-to-element indexing;
- interleaving or swizzling;
- leading dimensions and alignment;
- tail blocks and padding;
- operand transposition;
- consistency between offline packing, online packing, and GEMM consumption.

Use a dequantized reference to test values and an independent layout oracle to test bytes or indices. Passing only the final model metric can hide layout errors.

## Hardware Claim Gate

For native NVFP/MXFP efficiency claims, run on a GPU that supports the intended instruction and format path. For this skill's initial Blackwell scope, declare and verify SM100- or SM120-class execution. If the hardware is unavailable, report only numerical simulation, code readiness, or projected behavior; do not report native speedup.
