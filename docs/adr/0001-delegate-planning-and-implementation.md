# Delegate each plan and coordinate implementation per ticket

One orchestrator owns the run and delegates each plan to a fresh planning session. In attended planning the user works directly with the planner, while unattended planning follows the charter. The planner returns the spec, ticket dependencies, and outstanding decisions so the orchestrator can coordinate work across tickets.

Each ticket has one implementation session accountable for the candidate sent to independent review. The builder and TDD worker share one ticket worktree by default. They coordinate one behavior at a time. The TDD worker demonstrates the expected failure before the builder implements that behavior and verifies green.

The implementation session writes production code and delegates behavioral tests. It uses a native subagent when that agent can honor the TDD route and workspace requirements, and T3 delegation when the route requires another harness or a separate checkout.

Each ticket candidate receives independent review against its base commit. The PR then receives one independent review before merge, covering integration changes, including those that alter behavior or resolve conflicts. Each run, including one that ends early, gets a retrospective by default. The retrospective proposes changes for the user's approval.

A dependent ticket becomes eligible when its prerequisites land on the integration branch. Record the integration commit and verify the ticket checkout starts there. The orchestrator owns cleanup and resumption. Preserve parked or interrupted work and release landed worktrees once their commits and evidence are recoverable.

Reviewers inspect the committed diff between the recorded base and candidate. A reviewer who needs to execute code uses the idle ticket worktree at the verified revision or a checkout isolated at that revision.

Routine cleanup is deterministic. Under T3, record each delegate's task and thread IDs, branch, and checkout path. Use T3's worktree listing and the owning session's worktree status to reconcile those records. Verify landed commits, recoverable evidence, a clean checkout, and inactive users before release. Settle finished sessions through T3. Track physical worktree removal separately and verify it before reporting success. Prefer the host’s worktree removal action when available. Otherwise, after the same eligibility checks pass, use ordinary git worktree remove on the exact recorded path and verify both its disappearance and its removal from Git’s worktree registry. If Git refuses, preserve the checkout and pass the reason to the cleaner. Reserve a fresh cleaner session for ambiguous cases.

Setup saves reusable routes per role from the harnesses, models, and settings available in the environment. The machine routes file (`~/.config/autopilot/routes.md`) is the only model table, and Claude-native and T3 dispatch resolve the same routes. A run can override individual roles. A quota or runtime limit can trigger an authorized availability fallback. Repeated difficulty completing the work triggers implementation escalation. Disputed findings go to the arbiter. Exhausting the applicable route parks the affected ticket while independent tickets continue.

Count completed execution failures per ticket for builders and per PR for fixers. After the first failure, a fresh session on the same route receives the evidence and retries. After the second, attempt three uses the configured escalation route. An expected red test during TDD is a normal step. The five-fixer cap still bounds the repair loop.

A hard token, quota, or session-time limit preserves the current round. Confirm that the previous worker has stopped, reconcile partial edits against the last verified state, and hand the work to the next authorized availability fallback. A wait timeout while the delegate is active leaves it attached.

Checkpoint every handoff. A replacement orchestrator reconciles the saved ticket, task, thread, checkout, route, round and verified revision with runtime state. Resume supervision where supported. Park an ambiguous live assignment before dispatching another writer.
