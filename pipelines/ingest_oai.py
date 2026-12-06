"""Offline OAI-PMH XML -> staged discovery leads. Never writes canonical records.
Use only lawfully obtained pages; source terms and request limits must be audited first.
"""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

OAI = "{http://www.openarchives.org/OAI/2.0/}"
DC = "{http://purl.org/dc/elements/1.1/}"

def parse_page(payload, provider):
    root = ET.fromstring(payload)
    error = root.find(OAI + "error")
    if error is not None:
        raise ValueError(f"OAI error: {error.get('code')} {error.text}")
    rows = []
    for record in root.findall(".//" + OAI + "record"):
        h = record.find(OAI + "header")
        if h is None:
            continue
        identifier = h.findtext(OAI + "identifier")
        if not identifier:
            raise ValueError("Missing OAI identifier")
        key = hashlib.sha256((provider + "\0" + identifier).encode()).hexdigest()
        fields = {}
        m = record.find(OAI + "metadata")
        if m is not None:
            for child in m.iter():
                if child.tag.startswith(DC) and child.text:
                    fields.setdefault(child.tag[len(DC):], []).append(child.text.strip())
        rows.append({"candidate_id": key, "provider": provider,
                     "native_id": identifier, "datestamp": h.findtext(OAI + "datestamp"),
                     "deleted": h.get("status") == "deleted", "metadata": fields,
                     "status": "lead", "image_rights": "unknown"})
    token = root.findtext(".//" + OAI + "resumptionToken")
    return rows, token

def stage(pages, provider):
    seen, conflicts, manifest = {}, [], []
    for path in pages:
        payload = path.read_bytes()
        rows, token = parse_page(payload, provider)
        digest = hashlib.sha256(payload).hexdigest()
        manifest.append({"file": str(path), "sha256": digest, "records": len(rows),
                         "resumption_token": token})
        for row in rows:
            key = row["candidate_id"]
            if key in seen and seen[key] != row:
                conflicts.append({"candidate_id": key, "first": seen[key], "other": row})
            else:
                seen[key] = row
    return list(seen.values()), conflicts, manifest

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--provider", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("pages", type=Path, nargs="+")
    args = p.parse_args()
    rows, conflicts, manifest = stage(args.pages, args.provider)
    args.out.mkdir(parents=True, exist_ok=True)
    for name, items in [("candidates.jsonl", rows), ("conflicts.jsonl", conflicts)]:
        (args.out / name).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"{len(rows)} candidates; {len(conflicts)} conflicting versions; no canonical changes")
    return 1 if conflicts else 0

if __name__ == "__main__":
    raise SystemExit(main())
