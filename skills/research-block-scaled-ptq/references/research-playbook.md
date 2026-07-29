# Research Playbook

Use this playbook to move from an observation to a defensible block-scaled PTQ result.

## Two Coupled Loops

Run two loops that exchange constraints continuously.

The numerical loop asks:

1. What distributional or structural failure causes the baseline error?
2. Which information must be preserved?
3. What representation preserves it under the target bit and calibration budget?
4. Does the mechanism generalize across models, layers, tasks, and seeds?

The systems loop asks:

1. Which operations are offline and which execute per inference?
2. Can the online representation be consumed by native MMA instructions?
3. What extra reads, writes, launches, reductions, or GEMMs are introduced?
4. Does the full path improve the target workload after integration?

Do not finish one loop and hand the result to the other. A changed layout, scale rule, or residual path can alter both numerical behavior and kernel cost.

## Stage Gates

### Gate 0: Contract

Require a falsifiable question, target format contract, hardware target, workload, comparison set, commands, and promotion criteria.

### Gate 1: Baseline

Reproduce format-matched RTN numerics and the simplest valid hardware path. Save the environment and revision information.

### Gate 2: Diagnosis

Localize error by layer, tensor role, channel/token/block, magnitude, and scale behavior. Demonstrate that the chosen statistic predicts the observed degradation better than a simpler explanation.

### Gate 3: Representation

Describe the method as data structures and hardware operations, not only equations. List layouts, metadata, online work, kernel boundaries, and GEMM paths.

### Gate 4: Numerical prototype

Falsify quickly on a small but discriminative experiment. Compare against RTN and mechanism-specific ablations. Stop or revise if the effect is unstable.

### Gate 5: Kernel viability

Implement the critical path with a reference oracle. Profile first, optimize the largest measured cost, and retain evidence for every promoted candidate.

### Gate 6: Representative evaluation

Expand to the chosen models and tasks. Measure single kernels, overhead breakdown, model end to end, and framework end to end as required by the claim.

### Gate 7: Claim audit

Check that every abstract-level claim maps to a table, figure, ablation, profile, or reproducible command. Weaken any claim that exceeds its evidence.

## Decision Log

For each consequential choice, record:

- observation and evidence;
- alternatives considered;
- expected numerical effect;
- expected hardware effect;
- experiment that decides the choice;
- result and next action.

Preserve informative failures. A failed multi-format path, extra GEMM, scale view, or fusion boundary can explain why the final design exists.

## Minimum Iteration Unit

Keep one iteration bounded:

1. Change one mechanism or kernel decision.
2. Run the smallest correctness test.
3. Run a discriminative accuracy or error test.
4. Run a target-hardware performance test when runtime behavior changed.
5. Compare against the frozen baseline.
6. Promote, revise, or reject using predeclared criteria.

Avoid simultaneous algorithm, layout, and benchmark changes unless the experiment is explicitly testing their interaction.
