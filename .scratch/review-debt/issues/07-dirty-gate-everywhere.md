# 07 — Gate on a dirty tree in every mode, not just --scan

**What to build:** a dirty working tree stops a run in `--map`, queue and
`--local` mode too, the way it already skips a repo in `--scan`. Today those
modes print the uncommitted count as a trailing comment and drive anyway, which
means the one guard that actually caught the in-flight session only works on the
path nobody scopes a run to.

**Blocked by:** 04

**Status:** ready-for-agent

- [ ] A dirty tree makes single-scope modes refuse, naming the count
- [ ] The refusal is distinguishable from "nothing workable" by exit code
- [ ] `--scan` keeps skipping just the dirty repo and carrying on
- [ ] A test covers the refusal
