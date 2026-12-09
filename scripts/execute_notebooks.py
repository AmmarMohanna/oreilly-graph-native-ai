"""Execute both notebooks in fresh kernels and retain inspectable outputs."""
from pathlib import Path
import base64
import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[1]
output = root / "build"
output.mkdir(exist_ok=True)
for source in sorted(root.glob("0*.ipynb")):
    nb = nbformat.read(source, as_version=4)
    NotebookClient(nb, timeout=300, kernel_name="python3",
                   resources={"metadata": {"path": str(root)}}).execute()
    nbformat.write(nb, output / source.name)
    count = 0
    for cell in nb.cells:
        for result in cell.get("outputs", []):
            if "image/png" in result.get("data", {}):
                count += 1
                (output / f"{source.stem}-{count}.png").write_bytes(
                    base64.b64decode(result.data["image/png"]))
            if result.get("output_type") == "stream" and "COMPLETE" in result.get("text", ""):
                print(result.text.strip())
    print(f"Executed {source.name}; saved {count} figures.")
