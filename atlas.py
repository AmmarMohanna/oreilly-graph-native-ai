"""Small, inspectable graph models for the synthetic Atlas workshop."""
from copy import deepcopy
from pathlib import Path
import json

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import networkx as nx
import pandas as pd

CUTOFF = "2026-10-21 14:08"
ROLE_TYPES = {"Owner": "OWNS", "Contributor": "CONTRIBUTES_TO",
              "QA Engineer": "QA_FOR", "Observer": "OBSERVES",
              "Technical Advisor": "ADVISES"}
COLORS = {"person": "#0B5F87", "project": "#B53B21", "team": "#516278",
          "technical_question": "#926000", "meeting": "#72529D",
          "claim": "#72529D", "private": "#9D3455"}


def load_case(root):
    """Read only the supplied synthetic snapshot and explicit annotations."""
    root = Path(root)
    tables = {name: pd.read_csv(root / f"{name}.csv", dtype=str).fillna("")
              for name in ["employees", "projects", "project_assignments", "chat_log"]}
    assert tables["employees"].employee_id.is_unique, "Duplicate employee ID"
    assert tables["projects"].project_id.is_unique, "Duplicate project ID"
    employees = set(tables["employees"].employee_id)
    projects = set(tables["projects"].project_id)
    assert set(tables["projects"].owner_id) <= employees
    assert set(tables["project_assignments"].employee_id) <= employees
    assert set(tables["project_assignments"].project_id) <= projects
    assert set(tables["chat_log"].from_user) <= employees
    assert set(tables["chat_log"].to_user) - {""} <= employees
    annotations = json.loads((root / "thread_annotations.json").read_text())
    assert set(annotations["threads"]) == set(tables["chat_log"].thread_id)
    claims = json.loads((root / "claims.json").read_text())
    for claim in claims:
        assert claim["quote"] in (root / claim["source"]).read_text(), "Unsupported claim quote"
        assert claim["project_id"] in projects
    return tables, annotations["threads"], claims


def build_entity_view(tables):
    """Represent the register snapshot. No name-based identity matching."""
    graph = nx.MultiDiGraph(view="entity", source_cutoff=CUTOFF)
    for r in tables["employees"].to_dict("records"):
        graph.add_node(r["employee_id"], kind="person", label=r["name"], **r)
        team_id = "team:" + r["team"]
        graph.add_node(team_id, kind="team", label=r["team"])
        graph.add_edge(r["employee_id"], team_id, key="MEMBER_OF",
                       relation="MEMBER_OF", source=f"employees.csv:{r['employee_id']}")
    for r in tables["projects"].to_dict("records"):
        graph.add_node(r["project_id"], kind="project", label=r["name"], **r)
        graph.add_edge(r["owner_id"], r["project_id"], key="OWNS", relation="OWNS",
                       source=f"projects.csv:{r['project_id']}", known_at=CUTOFF)
    for r in tables["project_assignments"].to_dict("records"):
        relation = ROLE_TYPES[r["role"]]
        source = f"project_assignments.csv:{r['employee_id']}:{r['project_id']}:{r['role']}"
        if relation == "OWNS":
            edge = graph.get_edge_data(r["employee_id"], r["project_id"], "OWNS")
            assert edge is not None, "Owner assignment disagrees with the project register"
            edge.update(assignment_source=source, valid_from=r["start_date"])
        else:
            graph.add_edge(r["employee_id"], r["project_id"], key=relation,
                           relation=relation, source=source, valid_from=r["start_date"])
    return graph


def build_event_view(tables, annotations, claims, cutoff=CUTOFF):
    """Build events with rules and reviewed annotations, not model inference."""
    graph = nx.MultiDiGraph(view="event", source_cutoff=cutoff)
    for r in tables["employees"].to_dict("records"):
        graph.add_node(r["employee_id"], kind="person", label=r["name"])
    for r in tables["projects"].to_dict("records"):
        graph.add_node(r["project_id"], kind="project", label=r["name"])
    messages = tables["chat_log"]
    messages = messages[pd.to_datetime(messages.timestamp) <= pd.Timestamp(cutoff)]
    for thread, part in messages.groupby("thread_id", sort=True):
        part = part.sort_values("timestamp")
        annotation = annotations[thread]
        channel = part.iloc[0].channel
        private = channel.startswith("DM:")
        participants = sorted(set(part.from_user) | (set(part.to_user) - {""}))
        graph.add_node(thread, kind=annotation["kind"], label=thread,
                       channel=channel, private=private, participants=participants,
                       timestamp=part.iloc[0].timestamp, source=f"chat_log.csv:{thread}")
        graph.add_edge(thread, annotation["project_id"], key="ABOUT", relation="ABOUT")
        for i, r in enumerate(part.to_dict("records")):
            if annotation["kind"] == "announcement":
                relation = "POSTED"
            elif annotation["kind"] == "welcome":
                relation = "POSTED" if i == 0 else "WELCOMED"
            else:
                relation = "ASKED" if i == 0 else "ANSWERED"
            graph.add_edge(r["from_user"], thread, key=f"{relation}:{r['timestamp']}",
                           relation=relation, timestamp=r["timestamp"],
                           source=f"chat_log.csv:{thread}:{r['timestamp']}")
    for claim in claims:
        if pd.Timestamp(claim["source_date"]) > pd.Timestamp(cutoff):
            continue
        meeting = "M01" if claim["claim_id"] == "C01" else "M02"
        graph.add_node(meeting, kind="meeting", label=meeting, source=claim["source"],
                       source_date=claim["source_date"], private=False)
        graph.add_node(claim["claim_id"], kind="claim", label=claim["quarter"], **claim)
        graph.add_edge(claim["project_id"], claim["claim_id"], key="HAS_CLAIM", relation="HAS_CLAIM")
        graph.add_edge(claim["claim_id"], meeting, key="SUPPORTED_BY", relation="SUPPORTED_BY")
    return graph


def owner_from_table(tables, project="P001"):
    rows = tables["projects"].query("project_id == @project")
    if len(rows) != 1:
        raise ValueError("Expected exactly one project")
    employee_id = rows.iloc[0].owner_id
    person = tables["employees"].query("employee_id == @employee_id").iloc[0]
    return {"employee_id": employee_id, "name": person["name"],
            "source": f"projects.csv:{project}"}


def owner_from_graph(graph, project="P001"):
    owners = [(u, d) for u, _, d in graph.in_edges(project, data=True)
              if d["relation"] == "OWNS"]
    if len(owners) != 1:
        raise ValueError(f"Expected one current owner; found {len(owners)}")
    employee_id, edge = owners[0]
    return {"employee_id": employee_id, "name": graph.nodes[employee_id]["label"],
            "source": edge["source"]}


def can_read_thread(graph, thread, viewer):
    """Teaching policy: known employees see public threads; DM participants see their DM."""
    if viewer not in graph or graph.nodes[viewer].get("kind") != "person":
        return False
    node = graph.nodes[thread]
    return not node.get("private", False) or viewer in node.get("participants", [])


def visible_threads(graph, viewer, project="P001"):
    return sorted(u for u, _, d in graph.in_edges(project, data=True)
                  if d["relation"] == "ABOUT" and can_read_thread(graph, u, viewer))


def technical_contacts(graph, viewer, project="P001"):
    rows = []
    for thread in visible_threads(graph, viewer, project):
        if graph.nodes[thread]["kind"] != "technical_question":
            continue
        for person, _, edge in graph.in_edges(thread, data=True):
            if edge["relation"] == "ANSWERED":
                rows.append({"employee_id": person, "name": graph.nodes[person]["label"],
                             "thread": thread, "source": edge["source"]})
    return pd.DataFrame(rows, columns=["employee_id", "name", "thread", "source"]).drop_duplicates()


def launch_target(claims, as_of=CUTOFF):
    eligible = [c for c in claims if c["project_id"] == "P001"
                and pd.Timestamp(c["source_date"]) <= pd.Timestamp(as_of)]
    if not eligible:
        return None
    # The reviewed June decision supersedes the May plan in this case.
    # A general system also needs authority and explicit supersession rules.
    return max(eligible, key=lambda c: c["source_date"])


def source_messages(tables, graph, viewer, project="P001"):
    allowed = visible_threads(graph, viewer, project)
    messages = tables["chat_log"]
    return messages[messages.thread_id.isin(allowed)
                    & (pd.to_datetime(messages.timestamp) <= pd.Timestamp(graph.graph["source_cutoff"]))].copy()


def edge_table(graph, project=None):
    rows = [{"From": u, "Relationship": d["relation"], "To": v,
             "Source": d.get("source", "See linked event or claim")}
            for u, v, d in graph.edges(data=True)
            if project is None or v == project or u == project]
    return pd.DataFrame(rows)


def validate_owner(graph, tables):
    expected = owner_from_table(tables)
    try:
        actual = owner_from_graph(graph)
    except ValueError as exc:
        return {"Check": "Official owner", "Result": "FAIL", "Detail": str(exc)}
    ok = actual["employee_id"] == expected["employee_id"] and actual["name"] == expected["name"]
    return {"Check": "Official owner", "Result": "PASS" if ok else "FAIL",
            "Detail": f"Expected {expected['name']} ({expected['employee_id']}); got {actual['name']} ({actual['employee_id']})"}


def initial_history(tables):
    owner = owner_from_table(tables)
    assignment = tables["project_assignments"].query("project_id == 'P001' and role == 'Owner'").iloc[0]
    return [{**owner, "project_id": "P001", "valid_from": assignment.start_date, "valid_to": None}]


def transfer_owner(history, effective="2026-11-01"):
    """Separate hypothetical scenario; never modifies the source tables."""
    updated = deepcopy(history)
    active = [r for r in updated if r["valid_to"] is None]
    if len(active) != 1 or effective <= active[0]["valid_from"]:
        raise ValueError("Transfer must follow the start of one active ownership interval")
    active[0]["valid_to"] = effective
    updated.append({"employee_id": "DEMO-DANIEL", "name": "Daniel Kim", "project_id": "P001",
                    "valid_from": effective, "valid_to": None,
                    "source": "Hypothetical authorized change; demo identity only"})
    return updated


def historical_owner(history, when):
    matches = [r for r in history if r["valid_from"] <= when
               and (r["valid_to"] is None or when < r["valid_to"])]
    if len(matches) != 1:
        raise ValueError(f"Expected one owner at {when}; found {len(matches)}")
    return matches[0]


def draw_view(graph, mode="entity"):
    """Draw a focused, labeled projection, not every source relationship."""
    if mode == "entity":
        nodes = ["E001", "E002", "E005", "E006", "E003", "P001"]
        pos = {p: (0, 4-i) for i, p in enumerate(nodes[:-1])}
        pos["P001"] = (3.2, 2)
        edges = [(u,v,d["relation"]) for u,v,d in graph.edges(data=True) if u in nodes and v == "P001"]
        title = "View A: formal roles in the current Atlas register"
        subtitle = "Stable IDs preserve identity. Each label states a different responsibility."
    elif mode == "event":
        nodes = ["E005", "E006", "E002", "T101", "T102", "T103", "P001"]
        pos = {"E005":(0,3.7),"E006":(0,0.3),"E002":(0,2),
               "T101":(2.5,3.7),"T102":(2.5,2),"T103":(2.5,0.3),"P001":(5,2)}
        edges = [(u,v,d["relation"]) for u,v,d in graph.edges(data=True) if u in nodes and v in nodes]
        title = "View B: three technical threads support Marco"
        subtitle = "Focused projection: announcements, welcome, private DM, and meeting evidence are omitted."
    else:
        nodes = ["P001", "C01", "C02", "M01", "M02"]
        pos = {"P001":(0,2),"C01":(2.5,3.3),"C02":(2.5,0.7),"M01":(5,3.3),"M02":(5,0.7)}
        edges = [(u,v,d["relation"]) for u,v,d in graph.edges(data=True) if u in nodes and v in nodes]
        title = "Evidence: retain both plans and their dated sources"
        subtitle = "May: conditional Q3 target. June: revised Q4 target. Neither proves an actual launch."
    fig, ax = plt.subplots(figsize=(13, 6.3))
    fig.patch.set_facecolor("#FAFBFC")
    ax.set_facecolor("#FAFBFC")
    for u,v,label in edges:
        x,y = pos[u]; xx,yy = pos[v]
        start=(x+0.55,y); end=(xx-0.57,yy)
        arrow=FancyArrowPatch(start,end,arrowstyle="-|>",mutation_scale=16,
                              linewidth=1.8,color="#526273",connectionstyle="arc3,rad=0")
        ax.add_patch(arrow)
        # Offset labels along each edge to reduce crossings around the central participant.
        t=0.62 if label=="ANSWERED" else 0.48
        ax.text(x+(xx-x)*t,y+(yy-y)*t+0.12,label,fontsize=10,ha="center",va="center",
                color="#26394D",bbox=dict(facecolor="#FAFBFC",edgecolor="none",pad=1.5))
    for node in nodes:
        attr=graph.nodes[node]; x,y=pos[node]
        color=COLORS.get(attr.get("kind"),"#526273")
        ax.add_patch(FancyBboxPatch((x-0.48,y-0.31),0.96,0.62,
                                    boxstyle="round,pad=0.05,rounding_size=0.10",facecolor=color,edgecolor="white"))
        label=attr["label"]
        if attr["kind"]=="person": label=label.split()[0]+"\n"+node
        elif attr["kind"]=="meeting":label=node+"\n"+attr["source_date"]
        elif attr["kind"]=="project":label=label+"\n"+node
        ax.text(x,y,label,ha="center",va="center",color="white",fontsize=11,fontweight="bold")
    ax.set_xlim(-0.8,max(p[0] for p in pos.values())+0.8);ax.set_ylim(-0.6,4.8)
    ax.set_title(title,loc="left",fontsize=17,fontweight="bold",pad=15,color="#172B40")
    ax.text(0,-0.05,subtitle,transform=ax.transAxes,fontsize=10,color="#42566B")
    ax.axis("off");fig.tight_layout()
    return fig


def draw_results(checks):
    fig, ax = plt.subplots(figsize=(11, max(3.5, len(checks)*0.52)))
    ax.axis("off")
    for i, row in enumerate(checks.to_dict("records")):
        y=1-(i+0.6)/len(checks)
        ok=row["Result"]=="PASS"
        ax.text(0.02,y,row["Result"],color="#146B4B" if ok else "#A72E2E",weight="bold",fontsize=13)
        ax.text(0.16,y,row["Check"],fontsize=12,color="#172B40")
    ax.set_title("Validation results from this run",loc="left",weight="bold",fontsize=17,pad=20)
    fig.tight_layout()
    return fig
