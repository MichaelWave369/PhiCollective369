# Stage 6 build receipt — E0a / 0.1.0 candidate

**SIMULATED · authority NONE · CANDIDATE_LOCAL_PASS.** Owner authorization: merged PR #1 and GMED to proceed with bounded implementation. Baseline b6082a70b931c0faafc2e4e9d95dd38e7abbfdf1. Controlling specification SHA-256 0c5d06fdbed7db3dd6cbc46762d5437337366bc5b50b7686b736cc200e944976. The candidate protocol freeze specifies implementation defaults requiring owner acceptance; it does not modify or supersede the specification.

## Requirements-to-build register

| Requirement | Candidate build evidence | Remaining qualification |
|---|---|---|
| FR-01 | Frozen profiles, plan hash, protocol document, strict profile validator | Owner review of candidate policy defaults |
| FR-02 | Balanced binary fixtures, explicit dependence mixture and null witnesses, exact rational oracle and enumeration | Independent examination of model and fixture generation |
| FR-03 | Six arms with shared cap and same cases; actual spent and unused units | Review comparator equivalence; not equal model compute |
| FR-04 | Initial freeze, indexed observation handles, peer snapshot, copy lineage and dissent dispositions | No real agent dialogue/confidence; handle identity is synthetic |
| FR-05 | Bounded ledger, query costs and refusals, no truth argument, terminal seal | No wall-clock timeout/runtime isolation; trusted in-process only |
| FR-06 | All six arms terminalize before scoring; strata and paired metrics; count abstentions/failures | Independent score recomputation pending |
| FR-07 | Canonical JSON/JSONL, exact row and stream hashes, replay/tampering tests | Full raw local outputs not checked in; CI artifact execution pending |
| FR-08 | Standard-library-only offline synthetic code; no model or peer calls | Independent source review pending |
| NFR-01 | Fixed bounded profiles, odd seats 1–9, one interaction phase, malformed-input tests | Full-profile resource measurement deferred |
| NFR-02 | Byte-identical canary replay; test timings separate | Cross-runner verification pending |
| NFR-03 | Abstract query/copy costs, cap and utilization accounting | No physical compute/latency claims |
| NFR-04 | No declared winner; fixed algorithms, public seeds, synthetic-only data | Public fixture knowledge precludes blinded evaluation; leakage review pending |

## Milestones and evidence

1. E0a-01: protocol and profiles frozen as candidate defaults; exact spec pin.
2. E0a-02: implement sources, ledger, six arms, score/summary, CLI and independent mathematical enumeration.
3. E0a-03: exercise hostile fixtures and run/replay canary. Python 3.12.16, 10 tests passed; 900 cases / 5,400 decisions; 25 oracle conditions equal exactly. After review, comparative scoring was moved after all six seals; rerun of tests and replay passed without changing any trace bytes.
4. E0a-04: package manifest, compact canary receipt, one explicitly selected recovery example (not a representative random sample) and test log; submit PR, configure CI.
5. E0b (deferred): independent Wayne review, address findings, owner-approved effect-size/statistical plan before full profile or promotion.

Commands: `python -m unittest discover -s tests -v`; `python -m phicollective.e0 run --profile canary --output .e0-output`; `python -m phicollective.e0 verify --output .e0-output`. Output paths must be new for generation. Local test log and trace/summary digests are retained in experiments/e0. Infra dependencies: Python 3.12; CI checkout/setup/artifact actions. No pip dependencies.

## Descriptive canary result and known deviations

Dissent preserved initial outputs and recovered 26 wrong-majority cases while abstaining 112 times. Its pooled correct count was 590/900, below majority's 690/900. Exposed-copy had identical final decisions to majority by design and overwrote 67 correct minority responses, across 47 cases with a correct minority. These are deterministic canary counts, not a claim about empirical effect sizes. The intentionally selected recovery example cannot demonstrate net benefit.

The full profile, external baseline comparisons, independent verification, uncertainty quantification, repeat host measurements, real-agent behavior, sandboxing and production integration remain out of scope. OQ-01/02 are candidate defaults; OQ-03/04/05 remain open as described in the freeze. Shared caps are matched opportunity, not matched realized cost; the unconditional witness and repeated-source controls spend the same n+2 units. No implication of independence from handle count. No independent or release-grade PASS. Rollback: discard this branch/PR; no peer or mainline changes.

Integrity: see experiments/e0/candidate-integrity.json. Detached manifest does not hash itself. Exact full trace and summary are reproducible, with CI artifact configuration; compact evidence is not a substitute for raw review.
