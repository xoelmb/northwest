"""Check acquired visual files against manifest and canonical rights; decode every image."""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
def audit(out):
    manifest=json.loads((out/"manifest.json").read_text(encoding="utf-8"))
    canonical={r["id"]:r for r in map(json.loads,(ROOT/"data/records/image.jsonl").read_text(encoding="utf-8").splitlines())}
    items=manifest["items"]
    assert len(items)==manifest["requested"]==len({r["id"] for r in items}),"Invalid manifest cardinality"
    verified=[]
    for r in items:
        if r["status"]!="downloaded": continue
        c=canonical[r["id"]]
        assert c["rights_status"]=="cleared"
        assert all(r[k]==c[k] for k in ("work_id","attribution","license_url","rights_checked_on"))
        assert r["source_page"]==c["url"] and r["requested_url"]==c["asset_url"]
        f=(out/r["file"]).resolve()
        assert f.parent==(out/"images").resolve() and f.is_file(),"Unexpected image path"
        payload=f.read_bytes()
        assert len(payload)==r["bytes"] and hashlib.sha256(payload).hexdigest()==r["sha256"],"Hash or length mismatch"
        with Image.open(f) as im:
            im.load()
            assert im.format in {"JPEG","PNG"}
            width,height=im.size
        verified.append({"id":r["id"],"file":r["file"],"width":width,"height":height,"sha256":r["sha256"],"bytes":r["bytes"],"attribution":r["attribution"],"license_url":r["license_url"],"source_page":r["source_page"]})
    assert len(verified)==manifest["downloaded"],"Receipt count mismatch"
    report={"requested":manifest["requested"],"verified_decoded":len(verified),"failed_acquisition":manifest["failed"],"items":verified,"note":"Machine verification only: identity and editorial inspection remain distinct."}
    (out/"audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Decoded and hash-verified",len(verified),"of",manifest["requested"])
    return 0 if len(verified)==manifest["requested"] else 1
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--out",type=Path,required=True);a=p.parse_args();raise SystemExit(audit(a.out))
