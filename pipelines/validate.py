"""Basic deterministic corpus integrity check; not historical or legal review."""
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
schema = json.loads((ROOT / "data/schema.json").read_text())
records, errors = {}, []
def err(where, msg):
    errors.append(f"{where}: {msg}")
def present(r, fields, loc):
    for k in fields:
        if not r.get(k):
            err(loc, f"missing {k}")
for typ in schema["types"]:
    p = ROOT / "data/records" / f"{typ}.jsonl"
    if not p.exists():
        err(p, "missing canonical collection")
        continue
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        loc = f"{p.name}:{i}"
        try:
            r = json.loads(line)
        except ValueError as ex:
            err(loc, str(ex))
            continue
        if not isinstance(r, dict):
            err(loc, "record must be object")
            continue
        present(r, schema["required"], loc)
        rid = r.get("id")
        if not isinstance(rid, str) or not rid.startswith(typ + ":") or not rid.split(":", 1)[1]:
            err(loc, "invalid type-prefixed ID")
            continue
        if rid in records:
            err(loc, "duplicate ID")
        records[rid] = (r, loc)
        if r.get("type") != typ:
            err(loc, "wrong collection type")
        for field in ("evidence_status", "editorial_status"):
            if r.get(field) not in schema[field]:
                err(loc, f"invalid {field}")
        if typ == "source":
            present(r, schema["source_required"], loc)
        else:
            if not isinstance(r.get("source_ids"), list) or not r["source_ids"]:
                err(loc, "requires source_ids")
        if typ == "image":
            present(r, schema["image_required"], loc)
            if r.get("rights_status") not in schema["rights_status"]:
                err(loc, "invalid rights_status")
            if r.get("rights_status") == "cleared":
                present(r, schema["cleared_image_required"], loc)
        if typ == "relation":
            present(r, schema["relation_required"], loc)
        for f in schema["date_fields"]:
            y = r.get(f)
            if y is not None and (type(y) is not int or y == 0):
                err(loc, f"invalid {f}")
        a, b = r.get("start_year"), r.get("end_year")
        if type(a) is int and type(b) is int and a > b:
            err(loc, "reversed date interval")
for rid, (r, loc) in records.items():
    for field in schema["reference_fields"]:
        refs = r.get(field, [])
        if not isinstance(refs, list):
            err(loc, f"{field} must be a list")
            continue
        for ref in refs:
            if not isinstance(ref, str) or ref not in records:
                err(loc, f"unresolved {field}: {ref}")
            elif field == "source_ids" and not ref.startswith("source:"):
                err(loc, f"not a source ID: {ref}")
    if r.get("type") == "relation":
        for f in ("from_id", "to_id"):
            ref = r.get(f)
            if not isinstance(ref, str) or ref not in records:
                err(loc, f"unresolved {f}: {ref}")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK: {len(records)} records; structural checks only")
