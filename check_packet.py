"""Validate the complete distribution from a fresh checkout."""
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "replay"))
from verify import strict_json, require

FILES = set("""
.github/workflows/replay.yml .gitignore .zenodo.json AGENTS.md CC-BY-4.0.txt
CHANGELOG.md CITATION.cff LICENSE LICENSE-NOTICE.txt PROVENANCE.json README.md
SOURCES.md TABLES.md VERIFICATION-RECORD.md changes.md check_packet.py claims.json
formal/Cubic.lean paper.pdf paper.tex replay/certificate.json replay/check.py
replay/check_table.py replay/numerical.tsv replay/verify.py
""".split())


def inventory():
    paths = set()
    for p in ROOT.rglob("*"):
        rel = p.relative_to(ROOT)
        if rel.parts[0] == ".git":
            continue
        require(not p.is_symlink(), "symlink " + str(rel))
        if p.is_file():
            paths.add(rel.as_posix())
    require(paths == FILES | {"MANIFEST.sha256"}, "missing or unregistered file")
    digests = {}
    for line in (ROOT / "MANIFEST.sha256").read_bytes().decode("ascii").splitlines():
        m = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        require(m, "manifest syntax")
        h, name = m.groups()
        require(name in FILES and name not in digests, "unknown or duplicate path")
        digests[name] = h
    require(digests and digests.keys() == FILES, "empty or incomplete manifest")
    return digests


def check_claims():
    doc = strict_json((ROOT / "claims.json").read_text())
    require(type(doc) is dict and set(doc) == {"model", "claims", "not_claimed", "unfinished"},
            "claim document keys")
    for k in ("not_claimed", "unfinished"):
        require(type(doc[k]) is list and doc[k] and
                all(type(x) is str and x.strip() for x in doc[k]), k)
    paper = (ROOT / "paper.tex").read_text()
    expected = {
        "family": ("thm:uniform", "-40 w^3/81 <= R <= 4 w^3/27"),
        "phase": ("sec:prior", "2 Var(T)"),
        "sign": ("sec:zero", "19/200-atan(2/21)>0"),
        "cubic": ("prop:cubic", "w^2/10+R, -w^3/32<R<0"),
        "formal": ("sec:lean", "w^2/16<H-alpha<w^2/8"),
    }
    require(type(doc["claims"]) is list, "claims list")
    for item in doc["claims"]:
        require(type(item) is dict and set(item) == {
            "id", "assumptions", "quantifiers", "conclusion", "label", "read",
            "evidence_files", "reproduce"}, "claim fields")
        require(all(type(v) is str and v.strip() for k, v in item.items()
                    if k != "evidence_files"), "claim text")
        require(item["id"] in expected, "unknown or duplicate claim")
        label, result = expected.pop(item["id"])
        require(item["assumptions"] == doc["model"] and result in item["conclusion"],
                "claim statement")
        require(label == item["label"] and paper.count(r"\label{" + label + "}") == 1,
                "claim label")
        files = item["evidence_files"]
        require(type(files) is list and "paper.tex" in files and len(files) > 1 and
                len(files) == len(set(files)) and set(files) <= FILES, "evidence")
        require(item["reproduce"] == "python3 -B check_packet.py && python3 -OB check_packet.py",
                "replay command")
    require(not expected, "missing claim")
    # Register the complete reviewed wording, independently of the file inventory.
    canonical = json.dumps(doc, sort_keys=True).encode()
    require(sha256(canonical).hexdigest() == "47bfdc09817e229f2ca40ae0069e9b9755f2119e1fc83865f93a83abc2e7690d", "changed claim text")


def main():
    hashes = inventory()
    check_claims()
    mode = "-OB" if sys.flags.optimize else "-B"
    result = subprocess.run([sys.executable, mode, "replay/check.py"], cwd=ROOT)
    require(result.returncode == 0, "replay failed")
    for name, digest in hashes.items():
        require(sha256((ROOT / name).read_bytes()).hexdigest() == digest, "digest " + name)
    print("OK 5 claims, 30 rows, 120 values, 4 closed boxes and manifest")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, RecursionError) as exc:
        sys.exit(f"REJECT {exc}")
