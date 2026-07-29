# Block-Scaled PTQ Research

[![Validate](https://github.com/actypedef/block-scaled-ptq-research/actions/workflows/validate.yml/badge.svg)](https://github.com/actypedef/block-scaled-ptq-research/actions/workflows/validate.yml)

An open Codex skill for designing, implementing, and evaluating post-training quantization research with block-scaled formats such as NVFP4, MXFP4, MXFP6, and MXFP8.

The skill turns a quantization idea into an evidence-backed workflow by treating numerical behavior, hardware representation, kernels, and evaluation as one coupled research problem. Its design perspective is informed by the progression from MicroMix to ARCQuant and SharQ.

## Scope

This repository provides a reusable **research workflow**, not a production quantization runtime. Use it to:

- Form falsifiable PTQ hypotheses and explicit format contracts.
- Diagnose block-scaled quantization error before selecting a correction.
- Co-design mixed precision, residual, or sparse-dense representations with kernels.
- Separate offline transformation from online inference overhead.
- Plan quantization, reorder, packing, fusion, GEMM, and reduction kernels.
- Enforce native SM100/SM120 evidence gates for NVFP/MXFP performance claims.
- Select representative accuracy tasks and baselines for the intended claim.
- Evaluate single kernels, overhead breakdowns, model execution, and vLLM/SGLang end to end.
- Record reproducible experiment contracts, raw measurements, ablations, and claim audits.

Repository-specific algorithms and kernels remain in their own implementation repositories. This skill defines how to research, connect, measure, and judge them.

## Quick Start

Clone the repository and install the skill into the Codex skill directory:

```bash
git clone https://github.com/actypedef/block-scaled-ptq-research.git
cd block-scaled-ptq-research
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R skills/research-block-scaled-ptq "${CODEX_HOME:-$HOME/.codex}/skills/"
```

Open a new Codex session if the skill list is not refreshed automatically, then invoke it explicitly:

```text
Use $research-block-scaled-ptq to design an NVFP4 PTQ research plan for activation outlier compensation on SM120.
```

Other representative requests:

```text
Use $research-block-scaled-ptq to audit whether this MXFP4 method has enough evidence for an end-to-end efficiency claim.
```

```text
Use $research-block-scaled-ptq to define the accuracy baselines, kernel benchmarks, overhead breakdown, and SGLang integration protocol for this PTQ idea.
```

## Research Workflow

The skill runs two coupled loops:

1. A **numerical loop** that establishes a format-matched baseline, attributes error, and tests a representation hypothesis.
2. A **systems loop** that maps the representation to layouts, online preparation, GEMM paths, fusion boundaries, and measured deployment cost.

The complete workflow uses explicit stage gates:

1. Define the research question, claim scope, format, hardware, workload, and promotion criteria.
2. Reproduce the simplest format-matched RTN baseline and validate its packed representation.
3. Attribute error by model, layer, tensor role, channel/token/block, clipping, rounding, and scale behavior.
4. Map every algorithm operation to offline work, online preparation, metadata, GEMM paths, and accumulation.
5. Falsify the numerical mechanism on a small discriminative experiment.
6. Implement and profile the critical kernel path against a correctness oracle.
7. Measure single kernels, overhead breakdown, operators, models, and serving frameworks as required by the claim.
8. Run mechanism and systems ablations, preserve informative failures, and audit every final claim.

A fake-quantization result cannot support a native kernel claim. A microbenchmark cannot support an end-to-end claim. A framework result without a lower-level breakdown cannot explain the speedup mechanism.

## Start a Study

Use the bundled artifacts as the research record:

- [Research brief](skills/research-block-scaled-ptq/assets/research-brief-template.md): hypothesis, format contract, representation, kernel contract, evaluation plan, and promotion gates.
- [Experiment manifest](skills/research-block-scaled-ptq/assets/experiment-manifest-template.json): machine-readable models, tasks, baselines, hardware, shapes, commands, and evidence paths.
- [Evidence report](skills/research-block-scaled-ptq/assets/report-template.md): correctness, accuracy, kernel performance, overhead breakdown, end-to-end results, profiles, and claim audit.

The experiment manifest intentionally contains `TODO` values. Fill it for the study, then validate it:

```bash
python3 skills/research-block-scaled-ptq/scripts/validate_experiment.py path/to/experiment.json
```

Aggregate raw benchmark observations using the documented CSV schema:

```bash
python3 skills/research-block-scaled-ptq/scripts/aggregate_benchmarks.py raw-results.csv --output summary.csv
```

Capture the execution environment before collecting evidence:

```bash
python3 skills/research-block-scaled-ptq/scripts/inspect_environment.py --repo path/to/implementation --output environment.json
```

## Skill Contents

```text
skills/research-block-scaled-ptq/
├── SKILL.md
├── agents/openai.yaml
├── assets/
│   ├── experiment-manifest-template.json
│   ├── report-template.md
│   └── research-brief-template.md
├── references/
│   ├── algorithm-design.md
│   ├── case-studies.md
│   ├── evaluation-protocol.md
│   ├── experiment-schema.md
│   ├── format-contracts.md
│   ├── kernel-co-design.md
│   └── research-playbook.md
└── scripts/
    ├── aggregate_benchmarks.py
    ├── inspect_environment.py
    └── validate_experiment.py
```

`SKILL.md` contains the orchestration workflow. Detailed material is loaded from `references/` only when the task needs it, keeping the default skill context compact.

## Kernel Tooling

The skill can use maintained external kernel capabilities when available:

- [KernelWiki and kernel-design-agent](https://github.com/mit-han-lab/kernel-design-agents) for current architecture evidence and bounded candidate development.
- NCU reporting workflows for profile-driven diagnosis and optimization planning.

These tools assist implementation. Only correctness and performance measurements on the declared target hardware count as evidence.

## Research Lineage

- [MicroMix](https://arxiv.org/abs/2508.02343): fine-grained mixed MXFP precision with offline channel allocation/reorder and format-specific GEMM paths.
- [ARCQuant paper](https://arxiv.org/abs/2601.07475) and [code](https://github.com/actypedef/ARCQuant): homogeneous NVFP4 residual compensation through augmented reduction channels and one GEMM path.
- [SharQ paper](https://arxiv.org/abs/2606.26587) and [code](https://github.com/actypedef/SharQ): hardware-valid sparse FP4 primary computation with dense FP4 residual recovery.

See [case-studies.md](skills/research-block-scaled-ptq/references/case-studies.md) for the reusable reasoning extracted from these works.

## Repository Validation

Create an isolated environment and run the same checks used by GitHub Actions:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python tools/validate_repo.py
python skills/research-block-scaled-ptq/scripts/validate_experiment.py --self-test
python skills/research-block-scaled-ptq/scripts/aggregate_benchmarks.py --self-test
python skills/research-block-scaled-ptq/scripts/inspect_environment.py --repo . --compact
```

The installable skill lives entirely under `skills/research-block-scaled-ptq`. GitHub-facing documentation, CI, and repository validation stay outside the skill directory so they do not consume skill context.
