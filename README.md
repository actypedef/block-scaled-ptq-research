# research-block-scaled-ptq

A Codex skill for designing, implementing, and evaluating post-training quantization research with block-scaled formats such as NVFP4, MXFP4, MXFP6, and MXFP8.

The skill turns a quantization idea into an evidence-backed research workflow by treating numerical behavior, hardware representation, kernels, and evaluation as one coupled design problem. Its research perspective is informed by the progression from MicroMix to ARCQuant and SharQ.

## What It Covers

- Falsifiable research questions and explicit format contracts.
- Error attribution for block-scaled PTQ.
- Mixed precision, residual compensation, and sparse-dense decomposition.
- Offline/online work separation and hardware-expressible representations.
- Quantization, reorder, packing, fusion, GEMM, and reduction kernels.
- Native SM100/SM120 performance gates for NVFP/MXFP claims.
- Accuracy, single-kernel, overhead-breakdown, model, and vLLM/SGLang end-to-end evaluation.
- Reproducible experiment manifests, raw benchmark records, and claim audits.

## Repository Layout

```text
.
├── skills/
│   └── research-block-scaled-ptq/
│       ├── SKILL.md
│       ├── agents/openai.yaml
│       ├── assets/
│       ├── references/
│       └── scripts/
├── tools/validate_repo.py
└── .github/workflows/validate.yml
```

The installable skill lives entirely under `skills/research-block-scaled-ptq`. Repository documentation and CI stay outside that directory so they do not consume skill context.

## Install

Clone the repository, then copy the skill into the Codex skill directory:

```bash
git clone <repository-url>
cd research-block-scaled-ptq
cp -R skills/research-block-scaled-ptq "${CODEX_HOME:-$HOME/.codex}/skills/"
```

Restart or reload the Codex session if the skill list is not refreshed automatically.

## Use

Invoke the skill explicitly:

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

Start a new study from:

- `assets/research-brief-template.md` for the hypothesis and design contract.
- `assets/experiment-manifest-template.json` for the executable experiment definition.
- `assets/report-template.md` for the final evidence report.

These paths are relative to `skills/research-block-scaled-ptq`.

## Research Model

The skill runs two coupled loops:

1. A numerical loop that diagnoses quantization error and tests a representation hypothesis.
2. A systems loop that maps the representation to layouts, online preparation, GEMM paths, fusion boundaries, and measured deployment cost.

The loops meet at explicit stage gates. A fake-quantization result cannot support a native kernel claim, a microbenchmark cannot support an end-to-end claim, and a framework result without a lower-level breakdown cannot explain the speedup mechanism.

## Kernel Tooling

The skill can use maintained external kernel capabilities when they are available:

- KernelWiki for current architecture and implementation evidence.
- kernel-design-agent for bounded candidate development and promotion.
- NCU reporting workflows for profile-driven diagnosis.

Those tools assist implementation; only measurements on the declared target hardware count as performance evidence.

## Validate

Install the repository validation dependency:

```bash
python3 -m pip install -r requirements-dev.txt
```

Run all local checks:

```bash
python3 tools/validate_repo.py
python3 skills/research-block-scaled-ptq/scripts/validate_experiment.py --self-test
python3 skills/research-block-scaled-ptq/scripts/aggregate_benchmarks.py --self-test
python3 skills/research-block-scaled-ptq/scripts/inspect_environment.py --repo . --compact
```

The experiment manifest template intentionally contains `TODO` values and should fail validation until it is filled for a real study.

## Research Lineage

- [MicroMix](https://arxiv.org/abs/2508.02343): fine-grained mixed MXFP precision with offline allocation/reorder and format-specific GEMM paths.
- [ARCQuant](https://arxiv.org/abs/2601.07475): homogeneous NVFP4 residual compensation through augmented reduction channels and one GEMM path.
- [SharQ](https://arxiv.org/abs/2606.26587): hardware-valid sparse FP4 primary computation with dense FP4 residual recovery.

See `references/case-studies.md` inside the skill for the reusable reasoning extracted from these works.
