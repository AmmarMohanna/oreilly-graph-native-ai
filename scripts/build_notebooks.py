"""Build tutorial notebooks with nbformat. Run from the repository root."""
from pathlib import Path
import hashlib
import json
import textwrap
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
REF = "v1.0.1"
FILES = ["atlas.py", "requirements.txt"] + [str(p.relative_to(ROOT)) for p in sorted((ROOT/"data").rglob("*")) if p.is_file()]
HASHES = {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}

SETUP = '''from pathlib import Path
import hashlib
import importlib.metadata as metadata
import subprocess
import sys
import urllib.request

REPOSITORY = "AmmarMohanna/oreilly-graph-native-ai"
DATA_REF = "REF_VALUE"
EXPECTED_HASHES = HASH_VALUES

# A local checkout works offline after dependency installation.
local = next((p for p in [Path.cwd(), Path.cwd().parent]
              if (p / "atlas.py").exists() and (p / "data/employees.csv").exists()), None)
ROOT = local or Path.cwd() / "atlas-workshop-v1"
ROOT.mkdir(exist_ok=True)
if local is None:
    base = f"https://raw.githubusercontent.com/{REPOSITORY}/{DATA_REF}/"
    for name, expected in EXPECTED_HASHES.items():
        target = ROOT / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists() or hashlib.sha256(target.read_bytes()).hexdigest() != expected:
            with urllib.request.urlopen(base + name, timeout=45) as response:
                payload = response.read()
            if hashlib.sha256(payload).hexdigest() != expected:
                raise ValueError(f"Unexpected file content: {name}. Reopen the published notebook.")
            target.write_bytes(payload)

print("Python:", sys.version.split()[0])
print("Source files verified. Checking package versions.", flush=True)
required = {"numpy":"2.2.6", "pandas":"2.2.3", "networkx":"3.4.2", "matplotlib":"3.10.0"}
missing = []
for package, version in required.items():
    try:
        if metadata.version(package) != version:
            missing.append(f"{package}=={version}")
    except metadata.PackageNotFoundError:
        missing.append(f"{package}=={version}")
if missing:
    print("Installing compatible binary packages:", missing, flush=True)
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "--only-binary=:all:", *missing])
sys.path.insert(0, str(ROOT))
print("Atlas data ready. CPU only. No API key required.")
print("Package versions:", {name: metadata.version(name) for name in required})
'''.replace("REF_VALUE",REF).replace("HASH_VALUES",repr(HASHES))

IMPORTS = '''import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from IPython.display import display
import atlas

tables, annotations, claims = atlas.load_case(ROOT / "data")
plt.rcParams.update({"figure.dpi": 120, "font.family": "DejaVu Sans"})
'''

def md(text): return nbf.v4.new_markdown_cell(textwrap.dedent(text).strip())
def code(text): return nbf.v4.new_code_cell(textwrap.dedent(text).strip())
def notebook(name, cells):
    nb=nbf.v4.new_notebook(cells=cells)
    nb.metadata={"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},
                 "language_info":{"name":"python","version":"3.12"},
                 "colab":{"name":name,"provenance":[]},"accelerator":"none"}
    for i,c in enumerate(nb.cells): c.id=f"cell-{i:02d}"
    nbf.validate(nb)
    nbf.write(nb,ROOT/name)

notebook("01_graph_views.ipynb",[
md('''# 1. From Atlas records to graph views

## Goal

Explain why Sara is the formal owner and Marco is a supported technical contact.
Construct entity, event, and evidence views from the same synthetic records.

**Live demonstration: 20 minutes, during course minutes 25–45.**
The presenter gives each result directly. You can rerun the notebook after the workshop.

The case stops on October 21, 2026, at 14:08. October 22 remains a launch target, not a verified outcome.

## Setup

Use a standard CPU runtime. Select **Runtime → Run all** in Colab.
The first cell downloads the small data packet and installs the required packages.
No upload, API key, GPU, or database service is required.

All people, messages, and projects are synthetic teaching material.
The private-message example illustrates application filtering. The public notebook does not provide a production security boundary.'''),
code(SETUP),code(IMPORTS),
md('''## Steps

### 1. Inspect the source packet

Lina needs an Atlas briefing for Friday, October 23. Her question combines formal responsibility with practical technical help.
The source files answer different parts of that question.'''),
code('''inventory = pd.DataFrame([
    {"Source": name + ".csv", "Rows": len(table)} for name, table in tables.items()
])
display(inventory)
display(tables["employees"][["employee_id", "name", "team", "role"]])
display(tables["projects"])
assert [len(tables[n]) for n in tables] == [6, 3, 6, 12]
print("Seven chat threads:", tables["chat_log"].thread_id.nunique())'''),
md('''**Observation:** Sara E001 and Sarah E004 are different employees. Atlas P001 already records Q4 and owner E001.
These facts give us checks before we create any graph.'''),
md('''### 2. Establish the simpler baseline

The owner ID already exists in the register. Join that ID to the employee table.
We expect Sara E001. A graph must justify any additional work beyond this answer.'''),
code('''owner_row = tables["projects"].query("project_id == 'P001'")
baseline = owner_row.merge(tables["employees"], left_on="owner_id", right_on="employee_id", suffixes=("_project", "_person"))
display(baseline[["project_id", "name_project", "employee_id", "name_person", "launch_date"]])
assert baseline.iloc[0].employee_id == "E001"'''),
md('''### 3. Construct the entity view

Employee IDs identify people; project IDs identify projects. Assignment roles define distinct edges.
The helper reads the CSV rows and retains a source reference on every formal relationship.
The project register supplies ownership; the assignment register confirms Sara's Owner role.'''),
code('''display(pd.DataFrame(atlas.ROLE_TYPES.items(), columns=["Source role", "Graph relationship"]))
entity = atlas.build_entity_view(tables)
display(atlas.edge_table(entity, "P001"))
atlas.draw_view(entity, "entity")
plt.show()'''),
md('''Read each path from the person to Atlas. Sara OWNS Atlas; Marco and Hannah CONTRIBUTE_TO Atlas.
Priya has the QA role, and Lina observes. These connections carry different meanings.'''),
code('''graph_owner = atlas.owner_from_graph(entity)
display(pd.DataFrame([atlas.owner_from_table(tables), graph_owner], index=["Table baseline", "Graph query"]))
assert graph_owner == atlas.owner_from_table(tables)
print("Both methods return the same supported owner. This does not establish a speed advantage.")'''),
md('''### 4. Inspect one technical exchange

T101 contains Hannah's question and Marco's reply. Its timestamps show a six-minute interval.
The thread becomes an event with separate ASKED and ANSWERED relationships.'''),
code('''thread = tables["chat_log"].query("thread_id == 'T101'").sort_values("timestamp")
display(thread[["timestamp", "from_user", "to_user", "message_text"]])
reply_minutes = (pd.to_datetime(thread.timestamp).iloc[1] - pd.to_datetime(thread.timestamp).iloc[0]).total_seconds() / 60
assert reply_minutes == 6
print(f"Recorded reply interval: {reply_minutes:g} minutes")'''),
md('''### 5. Construct the activity view

The structured fields provide participants, timestamps, and channels.
The supplied annotations classify thread purpose and connect each thread to Atlas.

**These annotations are human-reviewed teaching inputs, not live LLM output.**
This keeps the core demonstration reproducible. An optional extension can compare model proposals with the reviewed labels.'''),
code('''display(pd.DataFrame.from_dict(annotations, orient="index").rename_axis("Thread"))
events = atlas.build_event_view(tables, annotations, claims)
atlas.draw_view(events, "event")
plt.show()'''),
md('''### 6. Select evidence for a technical contact

First apply the viewer's access policy. Then select technical-question threads and count distinct answers.
The expected evidence is T101, T102, and T103. T105 is a welcome; T106 is a private briefing exchange.'''),
code('''contacts = atlas.technical_contacts(events, viewer="E003")
display(contacts)
display(contacts.groupby(["employee_id", "name"]).thread.nunique().rename("Technical threads").reset_index())
assert set(contacts.thread) == {"T101", "T102", "T103"}
assert set(contacts.employee_id) == {"E002"}
print("Marco is a supported technical contact. Three replies do not prove complete expertise or availability.")'''),
md('''### 7. Connect claims to dated evidence

The register gives the current target. The meeting notes explain the change.
The supplied claim records preserve exact source passages for inspection.
The loader checks that each quoted passage exists in its source file.'''),
code('''display(pd.DataFrame(claims)[["source_date", "quarter", "status", "quote"]])
atlas.draw_view(events, "evidence")
plt.show()
print("Target recorded by May 21:", atlas.launch_target(claims, "2026-05-21")["quarter"])
print("Target recorded by the case cutoff:", atlas.launch_target(claims)["quarter"])'''),
md('''The June decision supersedes the May plan in this case. A general system also needs authority and conflict-resolution rules.
Neither source confirms an actual launch. The June note separately assigns Marco the compliance-change implementation.'''),
md('''### 8. Apply the explicit teaching access policy

For this exercise, known employees can read public project threads. Only DM participants can read their private thread.
Unknown viewers receive no chat records. This policy is a teaching assumption, not a complete company policy.

Lina and Marco participate in T106. Hannah does not. Compare their permitted thread lists before producing an answer.'''),
code('''access = pd.DataFrame([
    {"Viewer": name, "Visible threads": ", ".join(atlas.visible_threads(events, viewer)),
     "T106 allowed": atlas.can_read_thread(events, "T106", viewer)}
    for viewer, name in [("E003", "Lina"), ("E002", "Marco"), ("E005", "Hannah"), ("guest", "Guest")]
])
display(access)
assert atlas.can_read_thread(events, "T106", "E003")
assert not atlas.can_read_thread(events, "T106", "E005")'''),
md('''## Checks

These checks connect the output to the source facts. A graph drawing alone cannot establish correctness.'''),
code('''checks = pd.DataFrame([
    atlas.validate_owner(entity, tables),
    {"Check":"Sara and Sarah remain distinct", "Result":"PASS" if {"E001","E004"} <= set(entity) else "FAIL"},
    {"Check":"Three technical threads support Marco", "Result":"PASS" if set(contacts.thread)=={"T101","T102","T103"} else "FAIL"},
    {"Check":"Current target is Q4", "Result":"PASS" if atlas.launch_target(claims)["quarter"]=="2026-Q4" else "FAIL"},
    {"Check":"Hannah cannot retrieve T106", "Result":"PASS" if "T106" not in atlas.visible_threads(events,"E005") else "FAIL"}
])
atlas.draw_results(checks)
plt.show()
assert checks.Result.eq("PASS").all()
print("NOTEBOOK 1 COMPLETE: all five checks passed.")'''),
md('''## Next Steps

Sara answers the formal-owner question. Marco answers the technical-contact question, with limited supporting evidence.
The dated notes explain the target change. Access determines which sources each viewer can use.

Notebook 2 deliberately breaks these rules, then repairs and retests them.
The repository also includes a completed Contract and a blank worksheet.''')])

notebook("02_validation_and_change.ipynb",[
md('''# 2. Validate Atlas answers and preserve history

## Goal

Observe a wrong answer, trace its cause, repair the responsible component, and rerun the check.
Then apply a hypothetical ownership change without changing the earlier answer.

**Live demonstration: 20 minutes, during course minutes 85–105.**
This notebook runs independently of Notebook 1.

## Setup

Select **Runtime → Run all** in a standard CPU runtime.
The notebook downloads its own inputs. It requires no API key or database service.

All records are synthetic. Access rules below illustrate application behavior, not production authorization.'''),
code(SETUP),code(IMPORTS),
code('''entity = atlas.build_entity_view(tables)
events = atlas.build_event_view(tables, annotations, claims)
results = []
def record(label, condition):
    results.append({"Check": label, "Result": "PASS" if condition else "FAIL"})
    assert condition, label
print("Fresh models built from the same source snapshot.")'''),
md('''## Steps

### 1. Compare the same ownership task

Both methods receive the same register snapshot. The expected answer is Sara E001.
This is a correctness comparison, not a performance benchmark.'''),
code('''comparison = pd.DataFrame([atlas.owner_from_table(tables), atlas.owner_from_graph(entity)],
                          index=["Table baseline", "Graph query"])
display(comparison)
record("Baseline and graph agree on the owner", atlas.owner_from_table(tables) == atlas.owner_from_graph(entity))'''),
md('''### 2. Inject an identity collision

This deliberately wrong mapping merges Sara E001 into Sarah E004.
The graph still contains an ownership edge, but it now points to the wrong person.
The source-based test should display FAIL. The notebook continues because this failure is intentional.'''),
code('''broken_identity = nx.relabel_nodes(entity, {"E001": "E004"}, copy=True)
broken_identity.nodes["E004"]["label"] = "Sarah Lee"
identity_failure = atlas.validate_owner(broken_identity, tables)
display(pd.DataFrame([identity_failure]))
record("Identity test detects the injected merge", identity_failure["Result"] == "FAIL")
repaired_identity = atlas.build_entity_view(tables)
display(pd.DataFrame([atlas.validate_owner(repaired_identity, tables)]))
record("Canonical IDs repair the owner answer", atlas.validate_owner(repaired_identity,tables)["Result"] == "PASS")'''),
md('''**Result:** restore the identity mapping from the source IDs. A stronger answer prompt would still receive a corrupted graph.
Both similar names remain in the repaired test.'''),
md('''### 3. Select the wrong relationship

The next query selects a contributor and labels that person as the owner.
The graph contains correct relationships; the query chooses the wrong one.
Repair the relationship filter, then compare it with the authoritative register.'''),
code('''contributors = sorted(u for u, _, d in entity.in_edges("P001", data=True)
                      if d["relation"] == "CONTRIBUTES_TO")
wrong_owner = {"employee_id": contributors[0], "name": entity.nodes[contributors[0]]["label"]}
expected = atlas.owner_from_table(tables)
display(pd.DataFrame([
    {"Query":"Contribution used as ownership", **wrong_owner, "Result":"FAIL"},
    {"Query":"OWNS relationship", **atlas.owner_from_graph(entity), "Result":"PASS"}
]).fillna("Unsupported ownership claim"))
record("Wrong relationship fails the owner test", wrong_owner["employee_id"] != expected["employee_id"])
record("Ownership filter selects Sara", atlas.owner_from_graph(entity)["employee_id"] == "E001")'''),
md('''### 4. Reveal an access failure before aggregation

An unfiltered query returns all seven Atlas threads to Hannah, including T106.
The corrected path filters sources before returning text, counts, or summaries.
Lina remains an allowed participant. A correct policy must preserve both allowed and denied cases.'''),
code('''unfiltered = sorted(u for u, _, d in events.in_edges("P001", data=True) if d["relation"] == "ABOUT")
permitted = atlas.visible_threads(events, "E005")
display(pd.DataFrame([
    {"Path":"Unfiltered: deliberately wrong", "Viewer":"Hannah", "Thread count":len(unfiltered), "T106 visible":"T106" in unfiltered},
    {"Path":"Policy filter", "Viewer":"Hannah", "Thread count":len(permitted), "T106 visible":"T106" in permitted},
    {"Path":"Policy filter", "Viewer":"Lina", "Thread count":len(atlas.visible_threads(events,"E003")), "T106 visible":atlas.can_read_thread(events,"T106","E003")}
]))
record("Unfiltered query exposes the permission defect", "T106" in unfiltered)
record("Hannah's filtered sources exclude T106", "T106" not in set(atlas.source_messages(tables,events,"E005").thread_id))
record("Lina retains authorized access to her DM", atlas.can_read_thread(events,"T106","E003"))
record("Unknown viewer receives no chat evidence", atlas.visible_threads(events,"guest") == [])'''),
md('''### 5. Keep old plans without calling them current

Selecting the first claim returns the May Q3 target. The later decision changes the recorded target to Q4.
The query must state its date and use the case's supersession rule.
A target remains different from an observed launch.'''),
code('''stale_target = claims[0]["quarter"]
dated_answers = pd.DataFrame([
    {"Question date":date, "Recorded target":atlas.launch_target(claims,date)["quarter"],
     "Source":atlas.launch_target(claims,date)["source"]}
    for date in ["2026-05-21", "2026-06-11", "2026-10-21"]
])
display(dated_answers)
record("Current query rejects stale Q3", stale_target != atlas.launch_target(claims)["quarter"])
record("Earlier query preserves the May plan", atlas.launch_target(claims,"2026-05-21")["quarter"] == "2026-Q3")
record("Pre-source query returns no claim", atlas.launch_target(claims,"2026-05-01") is None)'''),
md('''### 6. Validate one membership edge

The employee record supports Sara MEMBER_OF Engineering. Its title does not define every form of management authority.
Check the employee ID, edge meaning, target, and source together.'''),
code('''membership = entity.get_edge_data("E001", "team:Engineering", "MEMBER_OF")
display(tables["employees"].query("employee_id == 'E001'")[["employee_id","name","team","role"]])
display(pd.DataFrame([{"From":"E001", "To":"Engineering", **membership}]))
record("Team field supports sourced membership", membership["relation"] == "MEMBER_OF" and membership["source"] == "employees.csv:E001")
record("Role title does not invent a LEADS edge", not any(d["relation"] == "LEADS" for _,_,d in entity.edges(data=True)))'''),
md('''### 7. Apply a hypothetical authorized change

Suppose Daniel Kim becomes the Atlas owner on November 1.
Daniel is absent from the supplied employee register. This separate scenario uses the explicit demo ID DEMO-DANIEL.
It does not change the source CSVs.

Close Sara's interval at November 1, then start Daniel's interval.
The interval includes its start and excludes its end. This avoids overlap at the handoff.'''),
code('''history = atlas.initial_history(tables)
updated_history = atlas.transfer_owner(history)
display(pd.DataFrame(updated_history).fillna("Open interval"))
history_answers = pd.DataFrame([
    {"Question date":date, "Owner":atlas.historical_owner(updated_history,date)["name"]}
    for date in ["2026-10-21", "2026-10-31", "2026-11-01", "2026-11-02"]
])
display(history_answers)
record("Historical ownership remains Sara", atlas.historical_owner(updated_history,"2026-10-21")["employee_id"] == "E001")
record("New ownership begins at the boundary", atlas.historical_owner(updated_history,"2026-11-01")["employee_id"] == "DEMO-DANIEL")
record("Original snapshot remains unchanged", atlas.owner_from_table(tables)["employee_id"] == "E001" and history[0]["valid_to"] is None)'''),
md('''### 8. Refresh the answer that depends on ownership

A cached current-owner answer can remain stale after the source changes.
Recompute the affected answer, while preserving the answer for October 21.'''),
code('''cache = {"current_owner": atlas.historical_owner(history,"2026-11-02")["name"]}
before_refresh = cache["current_owner"]
cache["current_owner"] = atlas.historical_owner(updated_history,"2026-11-02")["name"]
display(pd.DataFrame([{"Before refresh":before_refresh, "After refresh":cache["current_owner"],
                       "Historical answer":atlas.historical_owner(updated_history,"2026-10-21")["name"]}]))
record("Dependent current answer refreshes", before_refresh == "Sara Lee" and cache["current_owner"] == "Daniel Kim")'''),
md('''## Checks

The intentional failures demonstrate what the tests catch. The final checks confirm detection, repair, access behavior, and temporal boundaries.
These results concern the small synthetic case. They do not measure production accuracy, latency, or cost.'''),
code('''checks = pd.DataFrame(results)
display(checks)
atlas.draw_results(checks)
plt.show()
assert checks.Result.eq("PASS").all()
print(f"NOTEBOOK 2 COMPLETE: all {len(checks)} checks passed.")'''),
md('''## Next Steps

Use the table baseline for the owner lookup. Use dated, permitted sources for the launch explanation.
Combine those checks through a defined workflow for Lina's briefing.
Delay prediction needs labeled project history that this packet does not contain.

The completed Contract records these choices. The blank worksheet supports another task after the workshop.
An optional LLM experiment can propose annotations, but its results need the same identity, evidence, and access checks.''')])
print("Built both notebooks with release-pinned input hashes.")
