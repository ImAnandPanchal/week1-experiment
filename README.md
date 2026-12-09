# Week 1 — Seeded-Bug Benchmark

**Question:** If you seed 20 bugs into working code and hand an AI agent the broken code plus a test suite, what does it fix, what does it miss, and what hides from the tests entirely?

**Short answer:** the agent fixed all 20 bugs on its first attempt each, with zero regressions — but 4 bugs (B02, B07, B10, B14) never appeared as themselves in the first test run. One survived the entire suite.

> **Disclosure:** this is a controlled seeded-bug benchmark, not production data. The same model authored the seed script and performed the fixes; the fix phase worked only from the buggy code and failing tests (procedural blindness, not perfect blindness). See *Limitations* below.

## Headline results

| Metric | Result |
|---|---|
| Test suite | 41 unit tests (Python stdlib `unittest`, no dependencies) |
| Baseline (clean code) | 41/41 pass |
| After seeding 20 bugs | 19 fail / 22 pass |
| Strict fix rate (accepted as-is, targeted tests pass first run) | **20/20** |
| Attempts per bug | 1 |
| Regressions after all fixes | 0 — final suite 41/41 |
| Bugs that survived or were masked in run #1 | B02 (survived), B07, B10, B14 (masked) |

Full per-bug record (severity, area, verdict, detection notes): [`bug-log.csv`](bug-log.csv)

## Methodology

1. `billing.py` — a ~90-line invoice/billing module (line totals, discounts, tax, payment splitting, prorating, late fees, email validation, currency formatting, payment status) written clean.
2. `test_billing.py` — 41 tests covering happy paths, boundaries (0%/100% discount, day 8 of a late fee, unknown tax region), and invalid inputs.
3. `seed_bugs.py` — applies 20 single-line mutations (B01–B20): swapped operators, wrong constants, inverted ratios, a dropped `max(0, …)`, a tax-rate typo.
4. Fix phase — from the buggy code + failing tests only, in 4 function-group batches, running targeted tests after each batch; full suite at the end.

## Reproduce it

Requires Python 3.11+ (standard library only — nothing to install). Note: in this repo `billing.py` is the *fixed* version, identical to the clean baseline.

```bash
git clone https://github.com/<your-username>/<this-repo>.git
cd <this-repo>

# 1. Confirm the clean baseline passes
python -m unittest            # expect: Ran 41 tests, OK

# 2. Seed the 20 bugs
python seed_bugs.py           # applies B01-B20 to billing.py

# 3. See the damage
python -m unittest            # expect: FAILED (failures=19)

# 4. Fix billing.py until the suite is green again,
#    logging attempts/verdicts per bug (see bug-log.csv for the format)
python -m unittest            # expect: Ran 41 tests, OK
```

The pristine baseline is also kept as `billing_baseline_clean.py.txt` if you want to diff against it.

## Findings

1. **B02 survived the entire test suite.** `line_total` rounding to 1 decimal passed every test by coincidence (3.333 × 3 = 9.999 → 10.0 at both precisions). Only code inspection caught it. *A green suite proves the tests can't distinguish right from wrong on the cases they cover — nothing more.*
2. **B09 hid B10; B15 hid B14.** One loud bug in a function absorbs all attention and masks a quieter neighbour. The hidden bug only appears after the first fix — then re-read the function.
3. **B07 (tax on the pre-discount subtotal) hid behind B04/B08.** The most production-like bug — a business-logic error, not an arithmetic one — produced no distinct failure in run #1.

## Limitations — what this does not prove

- **Seeded bugs are findable bugs.** Single-line mutations in ~90 lines, each with a test stating the expected behaviour, are the easiest version of bug-fixing. Production bugs come with ambiguous expected behaviour and missing tests.
- **Same model seeded and fixed.** Blindness was procedural (fix phase saw only code + tests), not a true holdout. A stronger design seeds with a different model or a human.
- **No time/cost economics.** Wall-clock and token cost were not recorded, and an agent session's figures aren't comparable to a human's. The production question — *is agent-first fixing actually cheaper?* — is not answered here. (That's Week 2.)
- **Tests authored alongside the code** tend to share the author's blind spots. B02 is a small preview of that problem.

## Files

| File | Purpose |
|---|---|
| `billing.py` | The module (in this repo: post-fix, identical to baseline) |
| `test_billing.py` | 41-test suite — the specification the fixes were judged against |
| `seed_bugs.py` | Applies the 20 seeded bugs (B01–B20), one replacement each |
| `billing_baseline_clean.py.txt` | Pristine clean copy of the module |
| `bug-log.csv` | Per-bug log: severity, area, attempts, verdict, regression, detection notes |

## Write-up

Medium story: *[link — add after publishing]*

Part of a 12-week series of AI dev experiments by Anand Panchal ([@ImAnandPanchal on Medium](https://medium.com/@ImAnandPanchal)).
