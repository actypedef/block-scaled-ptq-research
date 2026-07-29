# Evaluation Protocol

Select experiments from the intended claim, not from a fixed checklist. The task suite may vary by model family and paper, but every selection needs a stated reason.

## Accuracy Evaluation

Choose tasks that expose the expected failure mode and support comparison with prior work. Consider:

- perplexity for language modeling stability;
- zero-shot or few-shot tasks for broad capability;
- reasoning, code, math, long-context, or domain tasks when the claim targets them;
- generation quality or task-specific metrics for non-text models;
- calibration-set and seed sensitivity.

Always report model revisions, tokenizer, evaluation harness and revision, prompts/templates, few-shot count, sequence length, calibration dataset and sample count, and metric definitions.

## Baseline Selection

Include these roles when relevant:

| Role | Purpose |
| --- | --- |
| Full precision | Establish the unquantized reference. |
| Format-matched RTN | Isolate benefit beyond the target format itself. |
| Representative PTQ | Compare with recognized methods addressing the same regime. |
| Hardware-native format | Show the practical supported path. |
| Closest mechanism | Isolate novelty against mixed precision, residual, smoothing, rotation, sparse, or reconstruction methods. |
| Ablation | Attribute gains to each component. |

Select representative published baselines from the papers and tasks most relevant to the claim. Do not maximize baseline count at the expense of reproducibility or fairness. Label reproduced, quoted, and unavailable results separately.

## Efficiency Levels

Use the levels required by the claim:

1. **Single kernel:** Measure each quantization, reorder, fusion, GEMM, sparse GEMM, reduction, and epilogue kernel in isolation.
2. **Overhead breakdown:** Attribute total operator time to preparation, GEMM paths, reductions, allocation, dispatch, launches, and synchronization.
3. **Operator or layer:** Measure the callable unit used by the framework at representative shapes.
4. **Model end to end:** Measure prefill/decode latency, throughput, memory, and accuracy over complete model execution.
5. **Framework end to end:** Measure the integrated vLLM or SGLang serving path with a declared workload.

Microbenchmarks cannot establish an end-to-end claim. End-to-end results without lower-level breakdown cannot explain the mechanism.

## Shape and Workload Coverage

Derive GEMM shapes from actual target models. Cover:

- prefill and decode;
- batch and token counts used in deployment;
- attention and MLP projections;
- small-M latency-bound and large-M throughput-bound regimes;
- aligned fast paths and supported tail shapes;
- single-GPU and distributed configurations if claimed.

For serving, report request input/output distributions, concurrency, scheduler settings, KV-cache policy, parallelism, sampling configuration, and steady-state criteria.

## Measurement Controls

Record and control:

- GPU model and compute capability;
- clocks, power limit, persistence mode, and thermal state when possible;
- CUDA, driver, compiler, PyTorch, CUTLASS, framework, and source revisions;
- build flags and architecture target;
- warmup, repetitions, synchronization, graph capture, and timing method;
- allocation and compilation outside the timed region;
- deterministic input generation and identical tensors across methods.

Report distributional statistics, not only the best run. Preserve raw samples. For small latency differences, repeat across process launches or randomized method order when practical.

## Fairness Audit

Before publishing a comparison, verify:

- the same numerical scope and output contract;
- equivalent workload and shapes;
- all required preprocessing is counted or disclosed;
- scale, metadata, sparse index, padding, and duplicate storage are counted;
- compilation and autotuning budgets are disclosed;
- unsupported formats are not presented as native hardware results;
- accuracy and performance correspond to the same implementation path.
