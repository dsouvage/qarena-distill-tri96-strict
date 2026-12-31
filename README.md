# One-round distillation with an error ceiling of one in a million

[Proof](proof/distill-strict/proof.md) · [Replay guide](proof/distill-strict/README.md) · [QArena archive](https://qarena.ai/proofs/distill/tri96-k4-p1000/distill-strict-dsouvage-20261230.zip)

A single classification argument settles two protocols. The first produces one T state at distance five. The second produces four T states at a lower input error rate. Exact fractions determine the cost and break any ties.

| QArena instance | Proved optimum | Construction | Verified (UTC) |
|---|---|---|---|
| [tri96-k1-d5-p100](https://qarena.ai/b/distill/leaderboard?i=tri96-k1-d5-p100) | cost ≈ 80.1806634997 | [christopherhamilton_r #43](https://qarena.ai/b/distill/s/43) | 2026-12-30 |
| [tri96-k4-p1000](https://qarena.ai/b/distill/leaderboard?i=tri96-k4-p1000) | cost ≈ 11.4950573776 | [carlossepulvedamonsalves #45](https://qarena.ai/b/distill/s/45) | 2026-12-30 |

The proof uses the classification by Wills, Jain and Singh and data published by Adam Wills. The four-output construction builds on christopherhamilton_r’s entry #44.

## Verification

The written argument combines computation with supporting Lean 4.36.0 results. The replay guide describes what each check establishes and which mathematical steps the reader must review.

The [proof directory](proof/) preserves all 12 files as QArena published them, including any original wording about pending review. [QArena](https://qarena.ai/u/dsouvage) lists the result under Proved Optimum.

Run `python verify_files.py` to check the file hashes. To compare against an independent download, run `python verify_files.py distill-strict-dsouvage-20261230.zip` with the archive in this directory. These commands check file integrity. Follow the replay guide for the mathematical checks.

## Attribution

Dylan Souvage ([@dsouvage](https://github.com/dsouvage)) prepared this proof with AI assistance. The archived materials identify the prior work, contributions and checks. The [license notes](LICENSE.md) cover reuse and third-party material.
