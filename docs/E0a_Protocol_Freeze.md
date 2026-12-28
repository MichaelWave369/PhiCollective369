# E0a — Candidate protocol freeze

Controlling artifact: merged Stage 3 specification v0.1, main commit b6082a70b931c0faafc2e4e9d95dd38e7abbfdf1; exact spec SHA-256 0c5d06fdbed7db3dd6cbc46762d5437337366bc5b50b7686b736cc200e944976. Owner merged PR 1 and authorized continuation (GMED). Remaining policy choices are proposed bounded implementation defaults below, offered for owner review in this PR, not independently approved research or release. No change to controlling spec.

**Candidate E0a / 0.1.0; SIMULATED / authority NONE.** The canary validates code paths and fixture replay; its small finite sample is not a benefit study. Full frozen profile is available but not executed for this candidate locally; a further owner decision and review precede a claim-seeking study. No model, network, arbitrary execution, private data or live peer integration. No dependency installation.

## Locked controls

- Seats n = 1,3,5,7,9; common-outcome mixture w = 0,1/4,1/2,3/4,1; p=7/10. Witness regimes: independent (accuracy 4/5), null (1/2), shared (same correctness draw as initial responses if common event occurs, otherwise independent at 4/5). Independence is a property of the synthetic generating model only. Repeated attempts use the first seat's initial value followed by fresh draws conditional on the same common event; source identity does not imply independent evidence.
- Seeds: development 369/636/963; holdout 117/225/441. Public SHA-256 keyed draws use rejection sampling; each even/odd truth pair balanced. Case IDs bind regime, split, seed, seat count and index. Deterministic illustrative fixtures, not unpredictability guarantees.
- Canary: 2 cases per seed-condition (900 total, 5,400 decisions). Full: 120 per seed-condition (54,000 cases, 324,000 decisions). Policy rules frozen before either run; no tuning. Code and seeds publicly reconstruct truth, so policy API separation is not security isolation or a blinded independent evaluation.
- Each response or witness query costs one unit; a simulated copy/revision costs one unit. All arms have cap n+2; unused units recorded. Initial responses frozen before exposure; at most one interaction round (two bounded queries or copies) and seal. No actual independent agents, token budgets or model debate.
- All six arms:
  1. Single: query seat 0, seal.
  2. Majority: query n initial seats, seal odd majority, no peer exposure.
  3. Exposed: freeze initial n, copy majority into up to two dissenting seats (lowest index first), then vote. Null anchoring control deliberately cannot improve an odd majority by this rule; it measures suppression and cost, not real debate quality.
  4. Dissent: freeze n, keep every initial response; if unanimous, seal without witnesses; else query two witnesses. If witnesses agree, adopt their value; on witness disagreement, abstain.
  5. Matched witness: same n initial seats, two witness queries unconditionally, same tie/decision rule; separates adaptive query policy from extra information. All arms retain traces for research auditing.
  6. Repeated source: n observations of a single synthetic source with the dependence above, then two witnesses unconditionally with same rule and cap. Single-attempt control still shown separately.
- No oracle label is passed to trusted fixed policy functions; broker exposes only valid handle queries, peer snapshot after initial freeze, bounded copy, seal. Comparative scorer runs only after all six policy decisions terminalize. This is in-process interface discipline, not a sandbox.
- Outcomes include correct, wrong, abstain, failed. Report all offered cases, accuracy and coverage, units and unused units, units per correct (undefined at zero correct), correct minority overwrite, wrong-majority recovery and paired dissent wins/losses/ties/delta against each arm per stratum. No universal winner, confidence estimate, efficiency assertion or statistical promotion. OQ-03 effect size and statistical method remain open before empirical promotion.

## Exact oracle and replay

Analytic majority probability in IID case is sum of binomial terms over k>n/2; mixture is w*7/10+(1-w)*IID. A separate finite-vector enumeration computes the same rational values; at w=1 all seat counts equal 7/10. Canary raw data generated under a newly created output directory; canonical JSONL rows carry digests and summary binds full stream digest. Replay recomputes all cases and policies exactly; author-built replay is not independent scientific evidence. CI runs canary with raw artifacts and read-only repository permission; no production deployment.

## Decisions and deviations

- OQ-01: witness agreement override / disagreement abstain; dependency model above proposed.
- OQ-02: explicitly specified repeated-source and exposed-copy controls above.
- OQ-03: no benefit or statistical inference claim; pending future pre-registration.
- OQ-04/05 and model integrations deferred.
- E0a is a bounded milestone: full profile construction and CLI supported, but local execution limited to canary; full study and independent verification deferred. This is not clearance of all Stage 9 gates.
- Rollback: abandon PR; no mainline or peer changes. Exact prior spec retained.
