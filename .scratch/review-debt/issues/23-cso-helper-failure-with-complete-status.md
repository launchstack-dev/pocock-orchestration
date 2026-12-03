# 23: A /cso run whose helper failed still reports complete

Status: needs-triage
Blocked by: None
Source: PR #12 Spec review (cso-t3), 2026-12-03.

## What happened

During cso-t3 ticket 01's fixture runs, `/cso`'s helper search returned `INVALID_SCHEMA: Search worker failed`, yet both runs reported **complete**. The auth finding came from the helper's fallback file reads. The spec's "clean" defers to `/cso`'s own status, so a degraded run could still count as clean.

## Proposal (recommended)

➡️ Treat a run whose report or log names a helper failure as **partial** in build's Security step (so it parks with the prerequisite named), and report the quirk upstream to gstack: a clean result from a degraded run is exactly what `/cso` itself says never to infer.

## Comments
