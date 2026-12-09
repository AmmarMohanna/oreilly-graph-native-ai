# Validation record

Validated on December 9, 2026, using release `v1.0.1`.

| Environment | Result |
| --- | --- |
| Local Python 3.12, fresh notebook kernels | 10 automated tests, 5 notebook 1 checks, and 18 notebook 2 checks passed. |
| GitHub Actions, Python 3.12 and 3.13 | Both jobs passed the automated tests and executed both notebooks. |
| Google Colab, separate fresh CPU runtimes | Both notebooks completed under Python 3.13.18. All final notebook checks passed. |

[Release validation run](https://github.com/AmmarMohanna/oreilly-graph-native-ai/actions/runs/48263310614)

Colab printed these completion messages:

```text
NOTEBOOK 1 COMPLETE: all five checks passed.
NOTEBOOK 2 COMPLETE: all 18 checks passed.
```

The tested package versions were NumPy 2.2.6, pandas 2.2.3, NetworkX 3.4.2, and Matplotlib 3.10.0.
Fresh Colab runs downloaded the source packet from the release tag and verified each file hash.
They required no API key, GPU, database, or prior notebook state.

The first release pinned an older NumPy version that attempted compilation in Colab's Python 3.13 runtime.
Release v1.0.1 corrects that dependency and requires binary packages during setup.

The generated diagrams and final result tables received a visual check.
The course deck contains the repository link and matching demonstration narration.
Mariam's original materials remain unchanged.

The two twenty-minute slots include narration, code execution, and inspection of sources and results.
The complete two-hour schedule remains a delivery plan, not a measured rehearsal duration.
These tests establish behavior for the synthetic packet. They do not establish production accuracy, security, cost, or latency.
