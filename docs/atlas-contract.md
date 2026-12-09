# Atlas Graph Modeling Contract

| Decision | Contract |
| --- | --- |
| Task | Prepare Lina's Atlas briefing with formal ownership, technical contacts, and the supported launch target. |
| Decision time | October 21, 2026, at 14:08. |
| Inputs | Four CSV files, two meeting notes, and explicit reviewed annotations. |
| Baseline | Join the project owner ID to the employee table. Use dated source retrieval for the launch explanation. |
| Identity | Employee and project IDs define identity. Similar names do not justify a merge. |
| Entity view | People, projects, and teams with typed formal relationships. |
| Event view | People, conversation threads, project references, dated claims, and source meetings. |
| Edge meaning | Ownership, contribution, QA, observation, membership, question, answer, and evidence support remain separate. |
| Evidence | Retain source file, record or thread ID, and date where available. |
| Access | Filter private threads before text retrieval, counts, or summaries. Test permitted and denied viewers. |
| Time | Preserve the conditional May Q3 plan and the superseding June Q4 target. State the query date. |
| Expected answers | Sara E001 owns Atlas. Marco E002 answered three technical threads. The current recorded target is Q4. |
| Negative tests | Similar-name merge, wrong relationship, private-thread exposure, stale target, and unsupported leadership edge. |
| Change | A separate hypothetical November transfer closes Sara's interval and opens Daniel's interval without overlap. |
| Refresh | Recompute affected current answers while retaining historical answers. |
| Value test | Compare the same task and evidence with the simpler baseline. No speed or cost claim follows from this example. |
| Limits | No observed launch, complete authority policy, production security, LLM evaluation, or delay-prediction dataset. |

The graph adds inspectable relationships for the combined briefing task.
The direct owner lookup still has a sufficient table-based solution.
