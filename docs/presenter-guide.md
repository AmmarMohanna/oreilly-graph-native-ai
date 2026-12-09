# Presenter guide

These demonstrations replace the two existing Atlas walkthroughs. They do not add forty minutes to the course.
Run both notebooks before delivery. Keep their outputs available if Colab cannot connect during the course.
Use the paragraphs below as read-aloud narration. The tables give private delivery instructions and timing.
The audience does not need to answer questions or run code during the session.

## Two-hour sequence

| Course time | Delivery |
| --- | --- |
| 0–5 | Introduction, slides 1–8 |
| 5–25 | Modeling concepts, slides 9–37 |
| 25–45 | Slide 38, then notebook 1 |
| 45–50 | Platform Q&A, slide 61 |
| 50–60 | Break, slide 62 |
| 60–85 | System choices, slides 63–85 |
| 85–105 | Slide 86, then notebook 2 |
| 105–110 | Platform Q&A, slide 92 |
| 110–117 | Closing discussion, slides 93–101 |
| 117–120 | Final platform Q&A, final slide |

Slides 39–60 and 87–91 remain visual references and a fallback for the same material.
Do not deliver their full narration after completing the corresponding notebook.
Return directly to slide 61 after notebook 1 and slide 92 after notebook 2.
The timings include cell execution, source inspection, diagram explanation, and narration. They are delivery targets, not measured rehearsal times.

## Notebook 1: build the views

| Elapsed time | Screen and action | Related slides |
| --- | --- | --- |
| 0–3 | Setup, inventory, and source IDs | 39–41 |
| 3–5 | Baseline join and expected owner | 42–43, 48 |
| 5–9 | Entity edges, drawing, and matching answer | 44–48 |
| 9–14 | T101, annotations, event drawing, technical contacts | 49–53, 56–57 |
| 14–17 | Dated claims, quotations, and source diagram | 54, 58 |
| 17–19 | Allowed and denied private-thread access | 55, 59 |
| 19–20 | Five final checks and Contract | 60 |

### Setup and source inspection

Lina needs an Atlas briefing for Friday. She needs formal responsibility, technical help, and an explanation of the launch target.
Those needs use different records. I will run the cells and explain their outputs.
You can follow the demonstration now and rerun it later.

The setup downloads the small source packet and checks its contents against the published release.
We use Python tables and an in-memory graph. No model service or database is involved.
The records are synthetic, so we can inspect every source without exposing company data.

The inventory gives us six employees, three projects, six assignments, and twelve messages.
The messages form seven threads. The two meeting notes preserve the earlier plan and the later decision.
Sara E001 and Sarah E004 have different IDs. Similar names do not make them the same person.

### Baseline and entity view

I start with the simplest owner lookup. The project register identifies Atlas as P001 and its owner as E001.
The join resolves E001 to Sara Lee. This gives us an expected answer before we construct a graph.

The entity view reads the same IDs and formal roles. Sara owns Atlas. Marco and Hannah contribute to Atlas.
Priya has the QA role, and Lina observes. Each edge states a specific responsibility.
The code uses CONTRIBUTES_TO and QA_FOR for the slide labels CONTRIBUTES and QA_ENGINEER. Their meanings stay the same.

Read each arrow from the person to the project. The edge table retains the record that supports the relationship.
The owner query selects OWNS. It returns the same answer as the table join.
This agreement establishes correctness for this question. It does not establish a speed advantage.

### Events and technical evidence

The register answers the formal question, but Lina also needs practical technical context.
In T101, Hannah asks about the retry handler. Marco answers six minutes later.
The timestamps and thread ID connect the two messages to one exchange.

The event view separates the person, their action, the thread, and its project.
Hannah asked T101. Marco answered T101. T101 concerns Atlas.
The thread retains its channel and source reference, so we can inspect the original messages.

These categories come from reviewed teaching annotations. We are not showing live language-model extraction.
A model could propose annotations in another implementation, but we would still need to check their meaning and evidence.

T102 and T103 repeat the technical-question pattern. Marco answers all three technical threads.
The table lists the three source references. This supports Marco as a technical contact within this sample.
It does not prove complete expertise or future availability.

The diagram deliberately shows those three exchanges. The full event model also contains announcements, a welcome exchange, and a private thread.
We exclude those categories from the technical-answer count. A reply in a welcome conversation does not become technical evidence.

### Dated claims and permissions

The May meeting records a conditional Q3 target. The June meeting changes the target to Q4, with October 22 as the planned date.
The notebook uses separate claim nodes. Each claim connects to its supporting meeting record.
The slide drawing attaches the claim to a relationship. Both designs preserve the same source and date distinction.

The dated query returns Q3 for the earlier plan and Q4 after the June decision.
The current register also records Q4. We do not confuse a target with an observed launch.
Our packet stops on October 21, so it cannot confirm the October 22 outcome.

Now the viewer becomes part of the query. Lina and Marco can use their private thread under our explicit teaching policy.
Hannah cannot use that thread, and an unknown viewer receives no chat evidence.
We filter sources before returning their text or counting them.

This public packet illustrates the rule. It is not a secure storage system.
The final checks confirm the supported owner, separate identities, three technical threads, current target, and denied private access.
Together, those results answer Lina with qualified evidence instead of one unsupported name.

## Notebook 2: validate and maintain

| Elapsed time | Screen and action | Related slides |
| --- | --- | --- |
| 0–2 | Independent setup and equal-task baseline | 87–89 |
| 2–5 | Inject and repair the similar-name merge | 90 |
| 5–7 | Select the wrong relationship, then repair it | 89–90 |
| 7–10 | Compare unfiltered and permitted evidence | 88–90 |
| 10–13 | Check dated claims and sourced membership | 89–90 |
| 13–17 | Apply the hypothetical transfer and test its boundary | 91 |
| 17–19 | Refresh the dependent answer and preserve history | 91 |
| 19–20 | Final checks and implementation choice | 89–91 |

### Baseline, identity, and meaning

We now turn the modeling decisions into tests. This notebook loads its own source packet and builds fresh views.
It does not depend on the previous runtime. The baseline and graph initially agree on Sara as the owner.

I now inject an incorrect identity mapping. It merges Sara E001 into Sarah E004.
The graph still has an ownership relationship, but the person is wrong. The source-based check displays FAIL.
That failure is expected here. The notebook checks that the test detects the defect.

I rebuild the view from the authoritative IDs. The owner check returns PASS, and the two people remain distinct.
Changing the answer prompt would not repair the corrupted identity mapping.

The next defect leaves the graph intact but selects the wrong edge type.
The query takes a contributor and calls that person the owner. It returns Marco instead of Sara.
The repair selects OWNS and compares the answer with the register again.
Correct nodes cannot compensate for the wrong relationship meaning.

### Access, time, and provenance

The unfiltered path returns all seven threads to Hannah. That includes the private thread between Lina and Marco.
The corrected path returns six threads to Hannah while retaining Lina's authorized access.
The unknown viewer receives none. These tests cover both permitted and denied behavior.

The count matters because a system can expose restricted information without quoting the original message.
Filtering only the final sentence would leave earlier counts and retrieved evidence exposed.
The policy must operate before the answer uses those sources.

The next defect chooses the first launch claim and presents Q3 as current.
The dated query preserves the May plan while selecting Q4 after the June decision.
Before the first source date, it returns no claim. Missing evidence does not become a guessed value.

We then inspect Sara's team field. It supports MEMBER_OF Engineering, with a reference to employees.csv.
The job title says Engineering Lead, but this demonstration does not invent a separate LEADS relationship.
That relationship would need its own definition and source rule.

### Authorized change and dependent answers

The final scenario introduces a hypothetical change on November 1. Daniel Kim becomes the Atlas owner.
Daniel is absent from the supplied register, so the example uses an explicit demo identity.
The original CSV files remain unchanged.

Sara's interval closes when Daniel's interval starts. The old interval excludes that boundary; the new interval includes it.
October 31 therefore returns Sara, and November 1 returns Daniel.
The October 21 answer also remains Sara. A current update must not rewrite the historical answer.

The cached answer still says Sara until we refresh it. We recompute the answer that depends on current ownership.
It then says Daniel, while the historical query still says Sara.
The refresh follows the dependency. A result that never used ownership does not require the same update.

The final checks confirm defect detection, repairs, permissions, dates, and the ownership boundary.
All eighteen checks should pass. The earlier FAIL tables demonstrate the defects that those checks detect.

For the owner lookup, the table baseline remains sufficient. The dated sources explain the changed launch target.
A defined workflow can combine permitted evidence for Lina's briefing.
Delay prediction needs labeled project history that this packet does not contain.
The completed Contract records these choices and their limits.
