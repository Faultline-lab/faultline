# Phase 1: the seeded simulator

Phase 1 asks a narrow question that production dashboards often miss: did recovery improve the
correct answer the user saw, or did it only make the service look available?

It runs without any model API. A seeded simulator creates the workload, injects known faults, and
records complete traces, so a detector or a recovery policy can be graded against ground truth. The
28 modules build on each other in order. Their folders are named `day01` to `day28` because the
committed evidence refers to those paths.

## Results

<!-- RESULTS:START -->
| Question | Result | Evidence and generating script | Reproduce |
|---|---|---|---|
| When does required tool depth break the naive reliability model? | **Measured success 0.818 versus naive 0.91833; first interval separation at 3 hops** | [result](day07/evidence/investigation.json) · [script](day07/scripts/run_q1.py) | `make day07-q1` |
| Does the frozen detector evaluation reproduce? | **Frozen test evaluation: F1 0.842105 over 17 samples** | [result](day13/evidence/eval_result.json) · [script](day13/scripts/make_evidence.py) | `make day13-evidence` |
| Does fallback preserve availability without preserving quality? | **Availability 0.6667 → 1.0 while strict quality among answers 1.0 → 0.75** | [result](day21/evidence/availability_quality_comparison.json) · [script](day21/scripts/make_evidence.py) | `make day21-q4` |
| Which reference cascade policy wins on correct success, cost, and latency? | **Reference P4: success 0.9325, mean cost 1.4656, p95 latency 50.0** | [result](day24/evidence/policy_comparison.json) · [script](day24/scripts/make_evidence.py) | `make day24-q5` |
| Do incident fixes fail before and stay fixed afterward? | **2 incidents replay red → green; Checkpoint 25 passes** | [result](day25/evidence/checkpoint_25.json) | `make day25-postmortems` |
| Does the frozen Day 01 to 27 test gate pass? | **433 tests collected and passed** | [result](day26/evidence/test_report.json) | `make reproduce` |
<!-- RESULTS:END -->

## Method

- A deterministic oracle requires the exact normalized answer and the required citation.
- Faults are declared as data and labelled when injected, outside what the system under test can see.
- Policies are compared on the same seeds, with Wilson or bootstrap intervals and paired tests.
- The semantic judge reached only κ = 0.5 against human labels, so it never decides success.
- Two incidents replay red under the old policy and green under the fix.

The intervals describe the configured simulator. They do not predict production failure rates.

## Reproduce

From the repository root:

```bash
make venv
make test              # every module suite
make reproduce-fast    # tests, frozen evaluation, fast experiments, and result audit
make reproduce         # the full gate
make container-reproduce
```

One module at a time: `make -C phase1 test-day24`. In the module documents, commands
that name a `dayNN/` path or a `make` target run from `phase1/`. The others run from that module's
own folder.

[REPRODUCE.md](REPRODUCE.md) is the frozen cold-start procedure for release `v0.27.0-rc1`. It clones
the original repository at that tag.

## Modules

| Module | Focus | Evidence |
|---|---|---|
| [01](day01/) | Deterministic environment and oracle | [evidence](day01/evidence/) |
| [02](day02/) | Bounded agent and typed contracts | [evidence](day02/evidence/) |
| [03](day03/) | Baseline across difficulty tiers | [evidence](day03/evidence/) |
| [04](day04/) | Complete failure tracing | [evidence](day04/evidence/) |
| [05](day05/) | Incident reconstruction | [evidence](day05/evidence/) |
| [06](day06/) | Exact replay boundary | [evidence](day06/evidence/) |
| [07](day07/) | Reliability versus tool hops | [evidence](day07/evidence/) |
| [08](day08/) | Reproducible fault injection | [evidence](day08/evidence/) |
| [09](day09/) | Schema and latency detectors | [evidence](day09/evidence/) |
| [10](day10/) | Wrong data versus provider errors | [evidence](day10/evidence/) |
| [11](day11/) | Semantic corruption and loops | [evidence](day11/evidence/) |
| [12](day12/) | Fault catalog | [evidence](day12/evidence/) |
| [13](day13/) | Versioned evaluation | [evidence](day13/evidence/) |
| [14](day14/) | Intervals and paired tests | [evidence](day14/evidence/) |
| [15](day15/) | Per-fault detection accuracy | [evidence](day15/evidence/) |
| [16](day16/) | Narrow judge validation | [evidence](day16/evidence/) |
| [17](day17/) | Subgroup measurement | [evidence](day17/evidence/) |
| [18](day18/) | Bounded repair and retry | [evidence](day18/evidence/) |
| [19](day19/) | Retry crossover | [evidence](day19/evidence/) |
| [20](day20/) | Breaker and fallback | [evidence](day20/evidence/) |
| [21](day21/) | Fallback availability versus quality | [evidence](day21/evidence/) |
| [22](day22/) | Recovery mechanism matrix | [evidence](day22/evidence/) |
| [23](day23/) | Cross-component cascade | [evidence](day23/evidence/) |
| [24](day24/) | Multi-objective policy choice | [evidence](day24/evidence/) |
| [25](day25/) | Replay-verified postmortems | [evidence](day25/evidence/) |
| [26](day26/) | Self-explaining reproducibility | [evidence](day26/evidence/) |
| [27](day27/) | Assumption-free cold-reader reproduction | [evidence](day27/evidence/) |
| [28](day28/) | Findings-first Q1–Q5 publication and claim audit | [evidence](day28/evidence/) |

The findings are written up in [the Phase 1 article](day28/ARTICLE.md), and the design is described in
[the architecture document](../docs/ARCHITECTURE.md).
