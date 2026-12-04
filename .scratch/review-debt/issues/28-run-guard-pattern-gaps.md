# 28: the run guard lets some guarded commands through

Status: needs-triage
Blocked by: None
Source: `/cso` at PR #21's head (run `1796351697645-fb9421daabac1388`, 2026-12-03) and the `/adhd` review of `run-guard.sh` at `0e546c6`, both from run `pocock-orchestration-2026-12-03`. The owner answered D3 in `.scratch/post-review-fixes/spec.md`: merge PR #21 as it is and fix these in their own ticket.

This repo is public, so the commands that pass are not written here. The detail is in `gstack-cso inspect 1796351697645-fb9421daabac1388`, in the `/adhd` delegate's thread (`prf-1203-06-adhd-r1`), and in the run's final message to the owner. All of these were live before PR #21, which did not change the pattern table.

1. `skills/autopilot/bin/run-guard.sh:108` · medium · `3f5d0a2e49ff2469ad161a1e4a3d8ce2`: the patterns are matched one line at a time.
2. `skills/autopilot/bin/run-guard.sh:7` · medium · `c70084726d4b80b9af592a0df6dff3c7`: the deploy pattern.
3. `skills/autopilot/bin/run-guard.sh:11` · low · `097275be615b96ae21900abce1a7a0cb`: the force-push pattern.
4. `skills/autopilot/bin/run-guard.sh:5` · low · `2c90b703bf6b82fe8239122753fcc78f`: the prefix that allows `git` global options.
5. From `/adhd`, same table: further spellings of push and deploy commands that match no category.
6. From `/adhd`: the hook finds the marker from the payload's working directory, and a payload whose working-directory field is not a string is let through.
7. From `/adhd`: only the Bash tool is guarded.

➡️ Recommended: `bug`. Items 1–5 are `ready-for-agent`: fix the table and the matching loop, one blocked-list test case per finding. No category is added, so `status` output stays the same. Items 6 and 7 are `ready-for-human`: 6 changes what the guard does outside a repository, which `tests/test_run_guard.py` asserts today as intended, and 7 changes what setup registers.

## Comments
