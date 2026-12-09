# Graph-Native AI: Atlas workshop

Two Colab demonstrations for Ammar Mohanna's two-hour O'Reilly workshop.
The examples connect the course's graph modeling decisions to executable checks.

| Notebook | Open in Colab | Course slot |
| --- | --- | --- |
| 1. Records, graph views, and evidence | [Open notebook 1](https://colab.research.google.com/github/AmmarMohanna/oreilly-graph-native-ai/blob/v1.0.1/01_graph_views.ipynb) | 25–45 minutes |
| 2. Validation, failure cases, and change | [Open notebook 2](https://colab.research.google.com/github/AmmarMohanna/oreilly-graph-native-ai/blob/v1.0.1/02_validation_and_change.ipynb) | 85–105 minutes |

[Workshop slides](https://docs.google.com/presentation/d/1otwCLZUmwlU5jUGGqB0WKaConPjJ8SAzUu4ecWMfEYQ/edit)

## Run a notebook

Open either Colab link. Select **Runtime → Run all**.
Use a standard CPU runtime. No API key, GPU, database, upload, or previous notebook is required.
Each notebook downloads a release-pinned source packet and checks its file hashes.

Notebook 1 returns Sara as the formal owner and Marco as a supported technical contact.
It separates the May Q3 plan from the June Q4 decision and demonstrates source access filters.
Notebook 2 injects defects, detects them, repairs them, and checks a hypothetical ownership change.
An intentional FAIL table shows a detected defect. All final checks must show PASS.

The presenter runs each demonstration. Students can follow the results without waiting for an interactive response.
Students can rerun or change the notebooks after the course.

## Workshop materials

- [Presenter guide and timing](docs/presenter-guide.md)
- [Completed Graph Modeling Contract](docs/atlas-contract.md)
- [Blank contract worksheet](docs/contract-worksheet.md)
- [Source packet and provenance](data/README.md)
- [Model and query functions](atlas.py)
- [Validation record](docs/validation.md)

## Run locally

Use Python 3.12 or 3.13 in a virtual environment.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest -q
python scripts/execute_notebooks.py
```

Executed notebooks and figures appear in `build/`. GitHub Actions tests both Python versions in clean kernels.
The Colab links use release v1.0.1. This release supports Colab's Python 3.13 runtime without compiling NumPy.

## Scope

All records are synthetic. Mariam Hussein prepared the original Atlas case packet.
The repository implements the reviewed workshop case and adds explicit teaching annotations and validation code.
The notebooks use deterministic rules and reviewed annotations. They do not call an LLM or measure LLM extraction quality.

The packet contains six employees, three projects, six assignments, twelve messages, and two meeting notes.
It stops on October 21, 2026, at 14:08. October 22 remains a target, not proof of an actual launch.
The access filter illustrates an application rule. A public notebook does not provide a production security boundary.
The November ownership transfer is a separate hypothetical scenario.
The examples establish correctness for this packet. They do not establish production accuracy, speed, cost, or predictive value.

## Rebuild notebooks

Run `python scripts/build_notebooks.py` after editing notebook source or input data.
The generator records input hashes. Publish its configured data tag before testing a fresh Colab session.
