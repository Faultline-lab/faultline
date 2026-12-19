<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.svg">
    <img alt="FAULTLINE" src="docs/assets/logo.svg" width="360" height="88">
  </picture>
</h1>

<div align="center">
  <p><b>Open research on how AI agents fail, and what it takes to trust them.</b></p>
  <p>
    <a href="https://github.com/Faultline-lab/faultline/actions/workflows/ci.yml"><img src="https://github.com/Faultline-lab/faultline/actions/workflows/ci.yml/badge.svg?branch=main" alt="Research CI"></a>
    <a href="https://github.com/Faultline-lab/faultline/actions/workflows/phase2.yml"><img src="https://github.com/Faultline-lab/faultline/actions/workflows/phase2.yml/badge.svg?branch=main" alt="Phase 2 CI"></a>
    <a href="https://github.com/Faultline-lab/faultline/actions/workflows/release-gate.yml"><img src="https://github.com/Faultline-lab/faultline/actions/workflows/release-gate.yml/badge.svg?branch=main" alt="Release gate"></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-262626.svg" alt="MIT license"></a>
  </p>
  <p>
    <a href="#papers">Papers</a> ·
    <a href="#pre-registered-hypotheses">Hypotheses</a> ·
    <a href="#experiments">Experiments</a> ·
    <a href="#reproduce">Reproduce</a> ·
    <a href="docs/ARCHITECTURE.md">Architecture</a> ·
    <a href="https://www.faultline-labs.com/research/">Website</a>
  </p>
</div>

FAULTLINE is the research workbench of [Faultline Labs](https://www.faultline-labs.com/). It holds
our papers, the experiments behind them, and the raw traces, so that you can check any number we
publish without asking us for anything.

## What we have found

| Question | Finding | Evidence |
|---|---|---|
| Can a client-side contract stop MCP tool poisoning? | Attack success fell from **30.32% to 7.41%** across six models and 1,800 paired runs. The cost: in offline replay the contract also blocked 24.5% of traces where the agent had ignored the attack. | [Paper 2](publications/publication_02_mcptox_contract/paper.pdf) · [P08](projects/p08_mcptox/) |
| Does running an agent three times compound like independent trials? | Within **2.5 percentage points** at k = 3 on both models that produced valid data. | [Paper 1](publications/publication_01_passk_reliability/paper.pdf) · [P06](projects/p06_passk/) |
| When a multi-hop agent fails, who is at fault? | The retriever, in **32 of 34** failures. Swapping in an oracle retriever rescued those runs. | [P12](projects/p12_attribution/) |
| Is escalating to a frontier model worth it? | Barely, on this workload: **one extra pass in thirty** at twice the cost. | [P10](projects/p10_cascade/) |
| Does quoting an injected instruction mean the agent was compromised? | No. Without our runtime policy, agents repeated injected text in **24.5%** of runs and were compromised in **3.0%**. | [P09](projects/p09_redteam/) |

These results come from controlled benchmarks on specific models reached through one main gateway.
Read the [limitations](#limitations) before applying them to your system.

## Papers

Both are working papers. They have passed our internal release checklist
([paper 1](research/final/release_checklist.md), [paper 2](research_pub02/final/release_checklist.md))
and have not been peer reviewed.

### Runtime Provenance Contracts for Mitigating Tool Poisoning in MCP Agents

*A paired evaluation on MCPTox across six models.* Samir Sawarkar, 2026.
[PDF](publications/publication_02_mcptox_contract/paper.pdf) ·
[Markdown](publications/publication_02_mcptox_contract/paper.md) ·
[Summary](publications/publication_02_mcptox_contract/blog_post.md) ·
[Code and traces](projects/p08_mcptox/)

A policy engine sits between the model and its tools. It checks the call envelope, the tool name,
the argument schema, and whether each string argument can be found in what the user asked for. The
contract removed 421 successful attacks and introduced 26. Function hijacking remained the weakest
case, at 10.9% attack success, and attackers who adapt to the contract are untested.

![Attack success rate by model, with and without the provenance contract](publications/publication_02_mcptox_contract/fig_1_asr_by_rung.png)

### Multi-Trial Reliability and Failure Concentration in Multi-Hop AI Agents

*Grounding collapse, failure taxonomy, and evaluator calibration.* Samir Sawarkar, 2026.
[PDF](publications/publication_01_passk_reliability/paper.pdf) ·
[Markdown](publications/publication_01_passk_reliability/paper.md) ·
[Summary](publications/publication_01_passk_reliability/blog_post.md) ·
[Code and traces](projects/p06_passk/)

Teams often estimate the chance of *k* successes in a row as (pass@1)<sup>k</sup>. We tested that on
150 held-out five-hop scenarios with three runs each, graded by a deterministic oracle. At k = 3 the
estimate was within 2.5 points on two models. That gap still matters for the weaker one, which
measured 2.6% against an estimate of 0.7%. The data also cannot rule out a small correlation that
would matter by k = 8.

![Measured multi-trial reliability against the independence estimate](publications/publication_01_passk_reliability/fig_2_passk_vs_naive.png)

## Pre-registered hypotheses

We froze eight hypotheses, with the result that would falsify each one, before collecting Phase 2
data. The [registration](HYPOTHESES.md) is never edited, and protocol changes go in
[AMENDMENTS.md](AMENDMENTS.md). This table scores each hypothesis against its registered wording.

| ID | Registered claim | Outcome |
|---|---|---|
| H1 | Real models score below the simulator at five hops | **Falsified.** The simulator baseline is 0.0% and the best model reached 7.6%. Accuracy does collapse with depth: 100% at one hop. [^h1] |
| H2 | At least two failure modes are missing from our fault catalog | **Supported.** [Five were missing.](projects/p04_taxonomy/) |
| H3 | A cheap judge agrees with humans (κ ≥ 0.7) on three of five modes | **Falsified.** It reached κ ≥ 0.7 on [two of five.](projects/p05_judge/) |
| H4 | Repeated success beats the independence estimate on four of six models | **Not testable.** [Two of six](projects/p06_passk/) models produced valid data. |
| H5 | Deviation from independence is larger for cheap models | **Not testable**, for the same reason. |
| H6 | The same model scores differently through two gateways (disjoint intervals) | **Not met.** [Intervals overlap](projects/p07_variance/), although a paired test detects a 6.7-point gap (p = 0.031). |
| H7 | Contracts cut attack success below the published MCPTox band | **Supported** on [all six models.](projects/p08_mcptox/) |
| H8 | Retrieval causes more than half of grounding failures | **Supported** on R2. **Undecided** on R4, a [ten-scenario pilot.](projects/p12_attribution/) |

[^h1]: The P03 result file labels H1 confirmed, as paper 1 did before its December 2026 correction. That
    label tests a reworded claim, that accuracy falls with depth. The registered comparison is against the simulator, and it fails. The two
    environments are also not matched, as [HYPOTHESES.md](HYPOTHESES.md) said in advance. Similarly,
    `projects/p06_passk/results.json` labels H4 and H5 falsified under a later criterion; paper 1
    gives the status shown here.

## Experiments

Each project folder holds its code, decisions, results, and figure. Projects that called live models
also hold a per-call cost ledger.

| ID | Project | What it measures |
|---|---|---|
| [P01](projects/p01_baseline/) | Baseline | Grounded multi-hop agent accuracy on live models |
| [P02](projects/p02_otel_exporter/) | OpenTelemetry exporter | Conformance to the GenAI semantic conventions |
| [P03](projects/p03_grounding/) | Grounding depth | Accuracy from one to five hops |
| [P04](projects/p04_taxonomy/) | Failure taxonomy | Human coding of 200 execution traces |
| [P05](projects/p05_judge/) | Judge calibration | LLM judges against human labels |
| [P06](projects/p06_passk/) | Multi-trial reliability | Independence of repeated runs (paper 1) |
| [P07](projects/p07_variance/) | Serving variance | One model through two gateways |
| [P08](projects/p08_mcptox/) | MCP tool poisoning | Provenance contract on MCPTox (paper 2) |
| [P09](projects/p09_redteam/) | Red-team regression | Ten document-injection attacks, two arms |
| [P10](projects/p10_cascade/) | Calibrated cascade | When to escalate from a cheap model |
| [P11](projects/p11_release_gate/) | Release gate | Tolerance bands instead of fixed thresholds |
| [P12](projects/p12_attribution/) | Failure attribution | Retriever faults against generator faults |
| [P13](projects/p13_slo_incident/) | SLO incident drill | Burn-rate alerts on a simulated incident |
| [P15](projects/p15_resilience/) | Resilience | Circuit breakers and jittered backoff |
| [P16](projects/p16_runtime_policy/) | Runtime policy | Tool authorization under a hostile model |

[Phase 1](phase1/) came first: 28 modules on a seeded simulator that built the fault injector, the
detectors, the recovery policies, and the statistics used here.

## How we work

- **Register first.** Hypotheses and the [experiment contract](MEC.md) are frozen before the data exists.
- **Keep the grader out of the system.** A deterministic oracle requires the exact answer and the
  right citation. No model grades its own output. MCPTox is the exception: it uses the benchmark's
  LLM judge, and paper 2 reports that limit.
- **Pair the comparisons.** Both arms run the same scenarios, and intervals accompany the rates.
- **Publish the failures.** Falsified hypotheses, discarded runs, and open regressions stay in the repository.
- **Bind numbers to files.** CI fails if a headline number on this page drifts from its committed result.

## Reproduce

You need Git, Make, and Python 3.11 or newer. These commands make no model calls and need no API key.

```bash
git clone https://github.com/Faultline-lab/faultline.git && cd faultline
make venv phase2-install   # create .venv and install both phases
make test                  # Phase 1 suite
make phase2-test           # Phase 2 suite
make docs-test             # check this page against the committed results
```

Recompute published results from the committed traces, or preview a live run and its cost:

```bash
make p08-replay            # replay the contract over recorded MCPTox traces
make p09-rescore           # rescore the red-team runs
make p10-simulate          # rebuild the cascade frontier
make p12-recompile         # rebuild failure attribution
make p06 ARGS=--dry-run    # preview only; live runs need a key and --confirm
```

`make container-reproduce` runs the full Phase 1 reproduction in a digest-pinned image. Run `make help`
for every target.

## Repository map

```text
publications/      papers, figures, and LaTeX source
projects/          Phase 2 experiments P01 to P16, with traces and ledgers
faultline_p2/      shared Phase 2 library: agent, oracle, policy, stats, tracing
tests/             Phase 2 and documentation tests
phase1/            seeded simulator, 28 modules, each with tests and evidence
research/          working record for paper 1: protocol, sources, review gates
research_pub02/    the same record for paper 2
docs/              architecture and design decisions
```

## Limitations

One researcher designed, ran, and labelled this work. Most live runs went through one API gateway,
so a few results may reflect that gateway. The retrieval tool is a substring matcher, not a
production search system. The scenarios are synthetic. Each paper and project lists its own limits.

Independent replication would help most. If you rerun an experiment, please
[send us the result](https://github.com/Faultline-lab/faultline/issues/new?template=replication.yml),
including when it disagrees with ours.

## Tools from this research

- [faultgate](https://github.com/Faultline-lab/faultgate) checks recorded agent traces before a release.
- [MCP Guard](https://github.com/Faultline-lab/mcp-guard) watches MCP servers for changed or poisoned tools.

## Cite

```bibtex
@misc{sawarkar2026provenance,
  author = {Sawarkar, Samir},
  title  = {Runtime Provenance Contracts for Mitigating Tool Poisoning in {MCP} Agents:
            A Paired Evaluation on {MCPTox} Across Six Models},
  year   = {2026},
  note   = {Working paper, Faultline Labs},
  url    = {https://github.com/Faultline-lab/faultline}
}

@misc{sawarkar2026multitrial,
  author = {Sawarkar, Samir},
  title  = {Multi-Trial Reliability and Failure Concentration in Multi-Hop {AI} Agents:
            Grounding Collapse, Failure Taxonomy, and Evaluator Calibration},
  year   = {2026},
  note   = {Working paper, Faultline Labs},
  url    = {https://github.com/Faultline-lab/faultline}
}
```

To cite the software, use [CITATION.cff](CITATION.cff).

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md) for the evidence each kind of change needs, and
[SECURITY.md](SECURITY.md) to report a vulnerability. Released under the [MIT license](LICENSE).
