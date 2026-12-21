---
name: principle-fresh-eyes
description: "Apply to any review of code, specs, plans or docs. The author cannot review their own work in the same context: use a goldfish that gets the artifact and a lens, and none of the conversation."
disable-model-invocation: true
---

# Fresh Eyes

The author of a piece of work cannot review it. They read what they meant, not what they wrote. Every justification they remember fills a gap that a newcomer would fall into. Review in a fresh context instead: a goldfish subagent that gets the artifact and a lens, and nothing from the conversation that produced the work.

- Give the goldfish the artifact and the code it touches. Withhold the reasons, the history and your opinion.
- Ask for concrete cases, not impressions. No case, no finding.
- The author triages each finding: fix it, contest it with a recorded reason, or ask the human. A finding is feedback, not proof.
- Use a new goldfish for every round. A goldfish that saw round one is an elephant now.
- A review run in the same context is a self-check. Call it that.
