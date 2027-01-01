"""Check the evidence inventory before tests generate fresh local observations."""
import argparse
import hashlib
from pathlib import Path


def inventory():
    files = sorted((p for p in Path("evidence").rglob("*") if p.is_file()),
                   key=lambda p: p.as_posix())
    rows = [
        "# Test evidence",
        "",
        f"{len(files)} public records at release time. Test methods are in "
        "[the verification guide](testing.md). The files span multiple editions, "
        "including interrupted runs, negative controls and retries. See the "
        "[acceptance results](acceptance.md) before interpreting them.",
        "",
        "| Record | Bytes | SHA-256 |",
        "| --- | ---: | --- |",
    ]
    for p in files:
        if p.is_symlink():
            raise ValueError(f"Evidence must be a regular file: {p}")
        data = p.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        rows.append(f"| [{p.name}](../{p.as_posix()}) | {len(data)} | `{digest}` |")
    return ("\n".join(rows) + "\n").encode(), len(files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="index the reviewed evidence set")
    args = parser.parse_args()
    index = Path("docs/EVIDENCE.md")
    content, count = inventory()
    if args.write:
        index.write_bytes(content)
    if content != index.read_bytes():
        raise SystemExit("Evidence differs from docs/EVIDENCE.md. Inspect changed records before reindexing.")
    print(f"PASS {count} records checked against {index.as_posix()}")
