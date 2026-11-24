---
name: flows
description: Map the user flows a product or feature serves and hang its features on them, before grilling or a spec. Use when planning from goals or a feature list, when a backlog is flat with no sense of the user's workflow, or when asked to map user flows, journeys or a story map.
---

# Flows

Features serve flows. A flat feature list hides which features matter, which are missing and what the thinnest usable version is. Map the flows first so planning hangs off them. The method is Jeff Patton's story map, cut down to what planning needs.

First read `GLOSSARY.md`, `docs/flows.md` if it exists, and the charter (`docs/agents/charter.md`) or the user's goals. Name actors and steps in the glossary's terms.

## 1. Actors and jobs

List who uses this (people, other systems, agents) and the job each one is trying to get done: "When <situation>, <actor> wants to <job>, so that <outcome>." One flow per job. Skip jobs the charter puts out of scope.

## 2. Backbone

For each flow, list the steps left to right as the actor experiences them. Steps are verbs from the actor's side ("pick a time"), not screens or modules. Name what starts the flow and where it ends, which is the outcome and not the last screen. Aim for 3–8 steps; more usually means two flows.

## 3. Branches

For each step, list only the branches that change what gets built:

- empty state (first use, nothing there yet), error and how the actor recovers, first time vs. the 1,000th;
- handoffs: another actor, an email, a wait, another system;
- abandon and resume.

## 4. Hang the features

Put every feature from the goals or backlog under the step it serves.

- **A feature under no step:** either it gets cut or a flow is missing. Raise it as a question.
- **A step with no feature:** a gap. Raise it as a question.
- **A feature under several flows:** it's shared, and probably a seam.

## 5. Slice

Draw release lines across the map. Slice 1 is the walking skeleton: the thinnest usable version of every backbone step of the main flow, end to end. Each later slice is an improvement a user would notice, not a technical layer.

## Output

Write `docs/flows.md`, one section per flow, and update it in place on later runs. Flows span the whole product, so they don't belong to one spec.

```markdown
## <Flow name>
<actor>: <job> · Starts: <trigger> · Ends: <outcome>

| Step | Features | Branches | Slice |
|---|---|---|---|
| <verb phrase> | <feature> | empty: … · error: … | 1 |
```

End with the open questions: unplaced features and steps with no feature.

Ask only what blocks the map itself, such as who the actors are or what a job's outcome is, with a recommended answer for each question. Under `/autopilot plan --auto`, the charter's Autonomy tiers answer instead. Every other open question goes in the list, not to the user. Stop once `docs/flows.md` is written; the grilling that follows asks the listed questions.

## What it feeds

- **`grill-with-docs`:** each backbone step is a root of the design tree, and the open questions are its first round.
- **UX:** storyboard and prototype whole flows, not single screens.
- **`to-spec`:** link `docs/flows.md` and group the user stories by flow step.
- **`to-tickets`:** slice 1 is the first tracer bullet.
- **Proof:** each flow's main path and its error branches are end-to-end checks, in the `verify-*` map or a `/qa` run.
