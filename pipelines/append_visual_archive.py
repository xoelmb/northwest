"""Append a bounded, reviewed acquisition manifest to the permanent preview archive.

Never replace differing bytes, never accept unreviewed IDs, never modify corpus records.
"""
import argparse,json,shutil,sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"site"))
from verify_media import MEDIA,canonical,index_text,verify,verify_entry

def load(path): return json.loads(path.read_text(encoding="utf-8"))
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    verify()
    records=canonical()
    manifest=load(MEDIA/"manifest.json")
    before={r["id"]:r for r in manifest["items"]}
    expected=load(args.batch)["image_ids"]
    assert isinstance(expected,list) and 0<len(expected)<=15 and len(set(expected))==len(expected)
    got=load(args.out/"manifest.json")
    assert len(got["items"])==len(expected)
    assert {r["id"] for r in got["items"]}==set(expected)
    prepared=[]
    for r in got["items"]:
        if r["status"]!="downloaded": continue
        path=verify_entry(r,records[r["id"]],args.out)
        with Image.open(path) as im:
            im.load()
            assert im.format in {"JPEG","PNG"}
            width,height=im.size
        entry={k:r[k] for k in ("id","work_id","file","sha256","bytes","source_page","requested_url","final_url","attribution","license_url","rights_checked_on","downloaded_at","modifications")}
        entry.update(width=width,height=height,license_label=r.get("license_label"),visual_kind=r.get("visual_kind"))
        assert r["id"] not in before or before[r["id"]]["sha256"]==r["sha256"]
        prepared.append((entry,path))
    assert len(prepared)==got["downloaded"]
    for entry,path in prepared:
        target=MEDIA/entry["file"]
        target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():
            assert target.read_bytes()==path.read_bytes(),"Refusing to overwrite differing bytes"
        else:
            shutil.copyfile(path,target)
        before[entry["id"]]=entry
    items=sorted(before.values(),key=lambda r:r["id"])
    (MEDIA/"manifest.json").write_text(json.dumps({"version":1,"items":items},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (MEDIA/"index.js").write_text(index_text(items),encoding="utf-8")
    lines=["# Créditos das imaxes","","Each preview is individually licensed; these rights do not apply to the rest of the site. Wikimedia-served preview bytes, not original masters.",""]
    for r in items:
        lines.append(f"- [{r['id']}]({r['source_page']}) — {r['attribution']}; [{r.get('license_label') or 'License'}]({r['license_url']}); {r['modifications']}")
    (MEDIA/"CREDITS.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    verify()
    print("New batch:",len(prepared),"of",len(expected),"archive total:",len(items))
if __name__=="__main__":main()
