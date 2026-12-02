"""Match every shipped declaration to the completed kernel build and its actual verdicts."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
record = json.loads((root / "acceptance.json").read_text())
modules = record["modules"]
paths = {p.stem: p for p in root.glob("*.lean")}
if set(paths) != set(modules) or record["exit"] != 0:
    raise ValueError("source coverage or kernel build status")
for name, path in paths.items():
    if hashlib.sha256(path.read_bytes()).hexdigest() != modules[name]["source_sha256"]:
        raise ValueError(name)
script_hash = hashlib.sha256((root / "build.sh").read_bytes()).hexdigest()
if script_hash != record["script_sha256"]:
    raise ValueError("kernel build command changed")
lines = record["stdout"].splitlines()
toolchain = (root / "lean-toolchain").read_text().strip().split(":v")[-1]
if record["compiler"] != lines[0] or f"version {toolchain}," not in lines[0]:
    raise ValueError("Lean version differs")
verdict = "upper_ge20 : ∀ (m : Nat), 20 ≤ m → Colorable (Torus m 12) 6 ∧ ∀ (n : Nat), 3 ≤ n → Colorable (Cylinder m n) 6"
axioms = "'CylinderGrid.Upper20.upper_ge20' depends on axioms: [propext, Classical.choice, Quot.sound]"
if verdict not in lines or axioms not in lines:
    raise ValueError("missing theorem type or unexpected axiom dependencies")
print(len(paths), "source modules match the accepted kernel build; recorded exit 0.")
print(verdict)
print(axioms)
