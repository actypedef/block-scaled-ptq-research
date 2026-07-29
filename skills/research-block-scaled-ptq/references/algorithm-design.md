# Algorithm Design

Design the PTQ mechanism from measured error and a realizable representation.

## Diagnose Before Correcting

Start with format-matched RTN and attribute degradation across:

- model, layer, and tensor role;
- weight versus activation error;
- channel, token, group, and block;
- clipping versus rounding versus scale quantization;
- magnitude, frequency, and persistence of outliers;
- task sensitivity and calibration stability.

Test whether the proposed importance statistic predicts actual loss or task degradation. Magnitude alone is a hypothesis, not a conclusion.

## Turn Observations Into Representations

Ask what information must survive quantization and how hardware will consume it. Common design families include:

- mixed element formats or precisions within a logical tensor;
- offline channel selection and permutation;
- primary quantization plus structured residual compensation;
- decomposition into sparse and dense components;
- alternate scale views over a shared value payload;
- clipping, rotation, smoothing, or reconstruction objectives.

For each family, write both equations and the physical representation. Include shapes, metadata, layouts, scale tensors, and accumulation behavior.

## Separate Offline and Online Work

Offline work may include calibration, selection, permutation planning, weight reordering, duplication, mask creation, scale preparation, and packing.

Online work may include activation statistics, normalization, permutation, quantization, scale generation, residual construction, packing, GEMMs, and reductions.

Minimize online work and make it visible in the overhead breakdown. Moving work offline is valid only when the transformation is independent of runtime inputs and does not change the workload contract.

## Prefer Hardware-Expressible Corrections

Evaluate a correction by asking:

1. Can it reuse the target block-scaled datatype?
2. Can it map to one native GEMM, or does it require multiple paths?
3. Can extra values be represented as an augmented dimension, structured sparse path, or shared payload?
4. Can preprocessing fuse with normalization or quantization?
5. Does the layout avoid intermediate materialization?

A more accurate decomposition can still lose end to end if it introduces costly quantization, packing, launches, or reductions.

## Freeze the Numerical Contract

Before kernel tuning, define:

- rounding and saturation behavior;
- scale computation and zero handling;
- selection or mask policy;
- residual definition and accumulation order;
- calibration dataset and sample count;
- deterministic seeds and tolerances.

Keep a slow reference implementation. Compare every optimized kernel against it on random, adversarial, boundary, and representative production shapes.

## Required Ablations

Select the relevant subset:

- RTN versus the complete method;
- each correction component removed independently;
- alternative importance metrics;
- selection or residual budget;
- block size and scale policy;
- homogeneous versus mixed-format realization;
- one-GEMM versus multi-GEMM mapping;
- fused versus unfused preprocessing;
- shared versus path-specific scale views;
- sensitivity across models, layers, tasks, and calibration samples.

Use failed alternatives to support the mechanism only when they are implemented and evaluated fairly.
