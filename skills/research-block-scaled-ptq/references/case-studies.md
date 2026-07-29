# Case Studies: MicroMix to ARCQuant to SharQ

Use these works as examples of research reasoning, not as a recipe that every project must repeat.

## Trajectory

| Work | Observation | Representation response | Kernel consequence | General lesson |
| --- | --- | --- | --- | --- |
| MicroMix | Uniform low precision does not allocate representational capacity where activation channels need it. | Select and reorder channels offline, then use mixed MXFP4/6/8 block-scaled precision. | Fuse online reorder and quantization; execute format-specific GEMM paths and accumulate their outputs. | Co-design selection, layout, and kernels to make fine-grained mixed precision practical. |
| ARCQuant | Fine-grained NVFP4 limits error locality, but critical activation channels can still dominate degradation; mixed formats and multiple GEMMs add overhead. | Quantize a homogeneous NVFP4 primary path, encode selected-channel error as augmented residual channels, and extend the reduction dimension. | Fuse RMSNorm, reorder, primary/residual quantization, and packing; consume an interleaved representation with one standard NVFP4 GEMM over the augmented dimension. | Search for an algebraically equivalent representation that removes heterogeneous formats and branch accumulation. |
| SharQ | Structured activation sparsity can accelerate the important path, but sparsification and FP4 quantization leave recoverable residual error. | Build a hardware-valid sparse FP4 backbone and a dense FP4 residual path; share the value payload while allowing path-specific scale views. | Fuse preparation and normalization; combine sparse and dense FP4 computation with compatible accumulation and layout contracts. | Treat sparsity pattern, residual definition, scale views, and kernel primitives as one representation problem. |

## MicroMix Pattern

MicroMix demonstrates the first systems question after an accuracy observation: can nonuniform precision be scheduled and packed efficiently enough to matter? Its path makes channel allocation and permutation offline decisions, then reduces online transformation cost through fusion. The remaining systems cost is structural: multiple formats imply multiple GEMM paths and output accumulation.

Paper: [MicroMix, arXiv:2508.02343](https://arxiv.org/abs/2508.02343)

## ARCQuant Pattern

ARCQuant begins from the remaining cost rather than only from the prior accuracy result. It asks whether critical-channel correction can stay within one homogeneous format and one GEMM. Sparse residual structure is converted into augmented reduction channels, moving selection and weight preparation offline while fusing runtime activation preparation.

This is a useful research move: identify which part of a successful predecessor blocks a stronger systems claim, then change the representation so the bottleneck disappears by construction.

Paper: [ARCQuant, arXiv:2601.07475](https://arxiv.org/abs/2601.07475)

Code: [actypedef/ARCQuant](https://github.com/actypedef/ARCQuant)

## SharQ Pattern

SharQ broadens the same reasoning from homogeneous quantization to sparsity-quantization composition. A sparse main path captures selected activation structure; a dense residual path recovers error. The important design detail is not merely adding residuals, but selecting a hardware-valid sparse pattern and coordinating values, scale views, preparation fusion, and the two compute primitives.

Paper: [SharQ, arXiv:2606.26587](https://arxiv.org/abs/2606.26587)

Code: [actypedef/SharQ](https://github.com/actypedef/SharQ)

## Reusable Questions

When studying a new idea, ask:

1. Which measured error mode survives the baseline format?
2. What is the smallest additional information that repairs it?
3. Can that information be encoded as reorder, augmentation, sparsity, a shared payload, or another native operand structure?
4. Which work can move offline?
5. Can online preparation fuse with an operation already reading the same tensor?
6. How many GEMMs, formats, launches, and reductions remain?
7. Which benchmark level can falsify the claimed benefit?

Do not assume that later always means better. MicroMix, ARCQuant, and SharQ optimize different representation and hardware tradeoffs; select the pattern that matches the target format, workload, and available primitives.
