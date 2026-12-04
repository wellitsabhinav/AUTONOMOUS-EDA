"""Render the Ibex manual figures from checkpoint geometry and native receipts."""

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Patch, Rectangle

ROOT = Path(__file__).resolve().parents[2]
BACKGROUND = "#0B1320"
PANEL = "#101C2C"
TEXT = "#EAF0F7"
MUTED = "#ACC0D5"
GRID = "#2C4056"
COLORS = {"logic": "#4C8B9D", "physical": "#53657B", "storage": "#FFBC6B"}


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source(path: Path) -> dict[str, str]:
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path)}


def theme(axis: Any) -> None:
    axis.set_facecolor(PANEL)
    axis.tick_params(colors=MUTED, length=3)
    for spine in axis.spines.values():
        spine.set_color(GRID)
    axis.xaxis.label.set_color(MUTED)
    axis.yaxis.label.set_color(MUTED)


def placement(
    geometry: Path, checkpoint: dict[str, str], destination: Path, *, title: str, wide: bool
) -> dict[str, Any]:
    native = ROOT / checkpoint["path"]
    if sha256(native) != checkpoint["sha256"]:
        raise ValueError(f"Checkpoint hash changed: {native}")
    with geometry.open(encoding="utf-8") as stream:
        kind, design, units, *outline = stream.readline().strip().split("\t")
        if kind != "design":
            raise ValueError("Missing OpenDB design record")
        scale = int(units)
        x0, y0, x1, y1 = [int(value) / scale for value in outline]
        cells: dict[str, list[Rectangle]] = defaultdict(list)
        for line in stream:
            kind, role, *bounds = line.strip().split("\t")
            if kind != "cell" or role not in COLORS:
                raise ValueError("Invalid OpenDB cell record")
            left, bottom, right, top = [int(value) / scale for value in bounds]
            cells[role].append(Rectangle((left, bottom), right - left, top - bottom))
    if len(cells["storage"]) != 992:
        raise ValueError(f"Unexpected storage population in {design}")

    figure, axis = plt.subplots(figsize=(11.2, 3.4) if wide else (7.1, 6.3))
    figure.set_facecolor(BACKGROUND)
    theme(axis)
    axis.set_aspect("equal")
    axis.set(xlim=(x0, x1), ylim=(y0, y1), xlabel="X (µm)", ylabel="Y (µm)")
    for role in ("physical", "logic", "storage"):
        patches = PatchCollection(cells[role], facecolor=COLORS[role], edgecolor="none")
        axis.add_collection(patches)
    axis.set_title(title, loc="left", pad=12, color=TEXT, fontweight="semibold")
    labels = {"logic": "Other logic", "physical": "Physical-only", "storage": "RF storage"}
    handles = [Patch(color=COLORS[role], label=labels[role]) for role in labels]
    axis.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.37 if wide else -0.13),
        ncols=3,
        frameon=False,
        labelcolor=TEXT,
    )
    figure.savefig(destination, dpi=150, facecolor=BACKGROUND, bbox_inches="tight", pad_inches=0.22)
    plt.close(figure)
    return {
        "design": design,
        "source_checkpoint": checkpoint,
        "geometry": source(geometry),
        "cell_counts": {name: len(cells[name]) for name in COLORS},
        "image_sha256": sha256(destination),
        "filename": destination.name,
    }


def stage_cost(receipt: Path, destination: Path) -> dict[str, Any]:
    run = json.loads(receipt.read_bytes())
    rows = run["native_stages"]
    expected = ("synth", "floorplan", "place", "cts", "grt")
    if tuple(row["name"] for row in rows) != expected:
        raise ValueError("Expected the five verified Ibex stages")
    stages = ("Synthesis", "Floorplan", "Placement", "CTS", "Global route")
    seconds = [row["seconds"] for row in rows]
    memory = [row["memory_kernel_peak_bytes"] / 2**20 for row in rows]

    figure, axes = plt.subplots(1, 2, figsize=(10.8, 4.6), layout="constrained", sharey=True)
    figure.set_facecolor(BACKGROUND)
    figure.suptitle("Ibex native stage costs", x=0.04, ha="left", color=TEXT, fontsize=16)
    for axis, values, title, unit, color in (
        (axes[0], seconds, "Observed wall time", "Seconds", "#6CB7E3"),
        (axes[1], memory, "Peak cgroup memory", "MiB", "#F8B76E"),
    ):
        theme(axis)
        axis.set(xlim=(0, 1.22 * max(values)), xlabel=unit)
        axis.set_title(title, loc="left", pad=10, color=TEXT, fontweight="semibold")
        axis.grid(axis="x", color=GRID, linewidth=0.7, alpha=0.7)
        axis.set_axisbelow(True)
        bars = axis.barh(stages, values, height=0.54, color=color)
        axis.bar_label(bars, labels=[f"{value:.1f}" for value in values], padding=5, color=TEXT)
    axes[0].invert_yaxis()
    figure.savefig(destination, dpi=150, facecolor=BACKGROUND, pad_inches=0.2)
    plt.close(figure)
    return {
        "receipt": source(receipt),
        "stage_names": list(expected),
        "fields": ["seconds", "memory_kernel_peak_bytes"],
        "image_sha256": sha256(destination),
        "filename": destination.name,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("geometry", type=Path, help="directory of verified OpenDB TSV exports")
    args = parser.parse_args()
    geometry = args.geometry.resolve()
    out = ROOT / "docs/images/ibex-bringup"
    out.mkdir(parents=True, exist_ok=True)
    characterization = ROOT / "docs/evidence/ibex-memory-characterization.json"
    record = json.loads(characterization.read_bytes())
    receipt = ROOT / "docs/evidence/ibex-bringup.json"
    figures = {
        "ibex": placement(
            geometry / "ibex-placement.tsv",
            record["as_built_ibex"]["grt"]["checkpoint"],
            out / "ibex-core-placement.png",
            title="Ibex cells at the global-route checkpoint",
            wide=False,
        ),
        "register_file": placement(
            geometry / "rf-placement.tsv",
            record["prototype"]["placed_checkpoint"],
            out / "register-file-placement.png",
            title="Standalone 32×32 register-file placement",
            wide=True,
        ),
        "stage_cost": stage_cost(receipt, out / "ibex-stage-cost.png"),
    }
    provenance = {
        "schema_version": 1,
        "renderer": f"OpenDB geometry and Matplotlib {matplotlib.__version__}",
        "characterization": source(characterization),
        "images": figures,
    }
    (out / "provenance.json").write_text(
        json.dumps(provenance, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )


if __name__ == "__main__":
    main()
