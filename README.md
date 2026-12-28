# ΦCollective369

**The architecture of collective intelligence.**

Intelligence through collaboration. Truth through verification. Unity without enforced conformity.

ΦCollective369 is a research laboratory for measuring when collaboration improves reasoning, when it adds cost without benefit, and when it propagates failure.

**Status: Stage 6 E0a executable synthetic laboratory candidate. Local canary passed; independent review, full study, model integration and production authorization remain pending.**

## Research charter

Nine lenses organize the investigation, without asserting that nine agents or any particular topology is optimal:

1. Independent reasoning
2. Cognitive diversity
3. Error correlation
4. Productive disagreement
5. Adaptive collaboration
6. Collective memory
7. Emergent problem-solving
8. Computational resource efficiency
9. Verifiable synthesis

The first experimental protocol compares reproducible synthetic binary tasks under equal declared evaluation budgets, including independent and shared-error regimes, single-agent and voting controls, and dissent-preserving procedures. The results may favor any baseline or reveal no reliable improvement.

## Boundary

- Altermath studies consequential relationships.
- ΦCortex and Vessie retain their own execution and interface responsibilities.
- ΦPrism discovers questions; ΦAdversary and Wayne Rider challenge and verify candidates.
- ΦTrust, ΦStream and TMC retain their own authority, resource and continuity boundaries.
- ΦCollective369 owns the comparative research protocols and evidence, not production orchestration.

## Stage 3

- [Master specification v0.1 Draft](docs/PhiCollective369_Master_Spec_v0.1.md)
- [Detached checker execution log](docs/PhiCollective369_Master_Spec_v0.1_Checker_Execution_Log.md)

## Stage 6 — E0a shared-error laboratory

Standard-library Python 3.12; no live models or network calls.

```sh
python -m unittest discover -s tests -v
python -m phicollective.e0 run --profile canary --output .e0-output
python -m phicollective.e0 verify --output .e0-output
```

Use a fresh output directory for each run. The canary exercises 900 generated cases across six policies (5,400 decisions). An independently derived mathematical formula and finite-vector enumeration agree for all 25 oracle conditions; the implementation and replay are author-built, not an independent scientific certification.

- [Protocol freeze](docs/E0a_Protocol_Freeze.md)
- [Build receipt and scope](docs/E0a_Build_Receipt.md)
- [Wayne handoff](docs/E0a_Wayne_Handoff.md)
- [Compact canary evidence](experiments/e0/canary-receipt.json)
- [Candidate integrity manifest](experiments/e0/candidate-integrity.json)

The full research profile is defined but has not been run. Raw canary traces are reproducible and the workflow is configured to retain them on CI. No empirical superiority claim. The existing license is retained.
