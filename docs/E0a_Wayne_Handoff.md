# Wayne Rider handoff — E0a candidate

**Requested disposition:** independent review of bounded synthetic implementation; authority NONE. No release or production authorization. Reviewer must not infer empirical advantage from canary.

## Inputs

- Merged Stage 3 specification and its checker log, pinned in the protocol freeze.
- Candidate protocol freeze, requirements register/build receipt, source and tests.
- Candidate integrity manifest, compact receipt, local test log, and selected illustrative trace.
- Raw trace/summary generated via command below (or CI artifact, after a successful run).

## Verification tasks

1. Verify controlling spec hash, manifest paths and byte digests; ensure no peer integration or unrelated modifications.
2. Inspect policy API and observation dependence, refusal/terminal boundaries and truth separation. Check fixed fixture construction and public seed limitations.
3. Recompute analytic majority probabilities independently for all 25 conditions, including n=1 and fully shared outcomes; verify exact finite enumeration.
4. Independently generate/inspect the 900-case canary. Check truth balance, unique case IDs, complete six-arm denominator, valid query order, unaltered initial dissent, cost, coverage, failed outcomes, minority overwrite and paired metrics. Independently recompute score totals from raw decisions rather than relying solely on author replay.
5. Repeat malformed profile, pre-freeze exposure, forbidden handles, duplicate query, overbudget, contradictory witnesses, post-seal and trace tampering negatives. Note that trusted in-process boundaries are not a security sandbox.
6. Compare raw hashes to the compact receipt. Investigate any mismatch; report evidence, deviations, failures, environment, and recommended PASS/FAIL/BLOCKED for this candidate scope only.

```sh
python -m unittest discover -s tests -v
python -m phicollective.e0 run --profile canary --output .wayne-e0
python -m phicollective.e0 verify --output .wayne-e0
```

No full-profile run, protocol changes, real model tests, release promotion or authority escalation without further owner review. Hold full-study claims until OQ-03 is pre-registered and independent evidence exists. Preserve both favorable and unfavorable results. Candidate local receipts are not Wayne's independent findings.
