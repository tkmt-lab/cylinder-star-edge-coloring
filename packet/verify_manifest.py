"""Check the complete distribution, including the claim-to-evidence links."""
import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = root / "MANIFEST.json"
entries = json.loads(manifest.read_text())["files"]
listed = {row["path"] for row in entries}
actual = set()
for path in root.rglob("*"):
    if path.is_symlink():
        raise ValueError(f"Unexpected symbolic link: {path}")
    if path.is_file() and path != manifest:
        actual.add(path.relative_to(root).as_posix())
if len(entries) != len(listed) or listed != actual:
    raise ValueError(f"Duplicate entries: {len(entries)-len(listed)}, missing: {listed-actual}, extra: {actual-listed}")
for row in entries:
    data = (root / row["path"]).read_bytes()
    if len(data) != row["bytes"] or hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise ValueError(row["path"])
paper = (root / "paper.tex").read_text()
claims = json.loads((root / "claims.json").read_text())["claims"]
labels = re.findall(r"\\begin\{(?:theorem|corollary|proposition)\}\\label\{([^}]+)\}", paper)
if labels != [c["id"] for c in claims] or len(set(labels))!=8:
    raise ValueError("claim labels or order")
for c in claims:
    links=c["verification_reports"]+c["evidence"]+c.get("scope_cross_references",[])
    for row in c["rows"]+c.get("proof_steps",[]):
        links.extend(row["evidence"])
    for name in links:
        if name not in listed: raise ValueError((c["id"],name))
print(len(entries),"files verified;",len(labels),"claim labels and all evidence paths verified.")
