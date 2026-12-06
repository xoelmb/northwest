"""Export an explicitly allowlisted, rights-aware static dataset.
Run from any directory. No raw heritage candidates, private staging or uncleared images.
"""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FIELDS={
  "work": [
    "id",
    "name",
    "start_year",
    "end_year",
    "date_precision",
    "date_note",
    "period_label",
    "medium",
    "discipline",
    "description",
    "location_label",
    "institution",
    "inventory",
    "related_ids",
    "source_ids",
    "editorial_status",
    "evidence_status",
    "attribution_note",
    "creator_attribution",
    "record_granularity",
    "inclusion_note"
  ],
  "person": [
    "id",
    "name"
  ],
  "style": [
    "id",
    "name",
    "kind"
  ],
  "source": [
    "id",
    "name",
    "url",
    "institution"
  ],
  "image": [
    "id",
    "name",
    "url",
    "asset_url",
    "attribution",
    "license_url",
    "license_label",
    "rights_checked_on",
    "work_id",
    "alt",
    "visual_kind",
    "modifications",
    "rights_basis"
  ]
}
def read(t):
    return [json.loads(x) for x in (ROOT/"data"/"records"/(t+".jsonl")).read_text(encoding="utf-8").splitlines() if x.strip()]
def build():
    out={}
    for t,keys in FIELDS.items():
        rows=read(t)
        if t=="image":
            rows=[r for r in rows if r.get("rights_status")=="cleared" and all(r.get(k) for k in ("license_url","attribution","rights_checked_on","asset_url","work_id","url"))]
        if t=="work":
            rows=[r for r in rows if r.get("evidence_status")!="lead"]
        out[t]=[{k:r[k] for k in keys if k in r} for r in rows]
    valid_work_ids={x["id"] for x in out["work"]}
    out["image"]=[x for x in out["image"] if x.get("work_id") in valid_work_ids]
    return out
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");args=p.parse_args()
    output=ROOT/"docs"/"data.js";payload=build();prefix="window.NORTHWEST = "
    if args.check:
        existing=output.read_text(encoding="utf-8").strip()
        assert existing.startswith(prefix) and existing.endswith(";"),"Bad static export"
        assert json.loads(existing[len(prefix):-1])==payload,"Static export out of date; run python site/build.py"
        assert len({r["id"] for r in payload["work"]})==len(payload["work"])
        assert all(r["license_url"] and r["attribution"] for r in payload["image"])
        print("Static export OK:",len(payload["work"]),"works,",len(payload["image"]),"licensed image references")
    else:
        output.parent.mkdir(exist_ok=True)
        output.write_text(prefix+json.dumps(payload,ensure_ascii=False,separators=(",",":"))+";\n",encoding="utf-8")
if __name__=="__main__":main()
