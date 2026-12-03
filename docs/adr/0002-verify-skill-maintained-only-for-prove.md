# The verify skill is maintained only for Prove

Only `/autopilot verify` creates or refreshes the verify skill. It runs when called directly or when setup or build calls it under `--prove`.

Prove is the only reader of the verify skill. The owner decided on 2026-11-04 that Prove is off by default. The acceptance checks are the run's end-to-end test.

Keep verify skill refreshes out of harden and `/autopilot run`. Routine hardening would maintain an artifact that neither harden nor the default run uses.
