"""Validate public preview archive against rights records, checksums and site index."""
import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MEDIA=ROOT/"docs/media"
def canonical():
    return {r["id"]:r for r in map(json.loads,(ROOT/"data/records/image.jsonl").read_text(encoding="utf-8").splitlines())}
def index_text(items):
    return "window.NORTHWEST_MEDIA = "+json.dumps({r["id"]:"media/"+r["file"] for r in sorted(items,key=lambda r:r["id"])},ensure_ascii=False,separators=(",",":"))+";\n"
def verify_entry(r,c,base):
    assert c["rights_status"]=="cleared"
    for k in ("work_id","attribution","license_url","rights_checked_on"):
        assert r[k]==c[k],(r["id"],k)
    assert r["source_page"]==c["url"] and r["requested_url"]==c["asset_url"]
    assert re.fullmatch(r"images/[a-f0-9]{24}\.(jpg|png)",r["file"])
    f=(base/r["file"]).resolve()
    assert f.parent==(base/"images").resolve()
    b=f.read_bytes()
    assert 0<len(b)<=8*1024*1024 and len(b)==r["bytes"]
    assert hashlib.sha256(b).hexdigest()==r["sha256"]
    assert (f.suffix==".jpg" and b.startswith(b"\xff\xd8\xff")) or (f.suffix==".png" and b.startswith(b"\x89PNG\r\n\x1a\n"))
    return f
def verify():
    m=json.loads((MEDIA/"manifest.json").read_text(encoding="utf-8"));assert m["version"]==1
    items=m["items"];c=canonical()
    assert len(items)==len({r["id"] for r in items})==len({r["file"] for r in items})
    for r in items: verify_entry(r,c[r["id"]],MEDIA)
    actual={p.relative_to(MEDIA).as_posix() for p in (MEDIA/"images").glob("*") if p.is_file()}
    assert actual=={r["file"] for r in items},"Unmanifested or missing binary"
    assert (MEDIA/"index.js").read_text(encoding="utf-8")==index_text(items),"Public media index out of date"
    print("Public media verified:",len(items),"files")
if __name__=="__main__":verify()
