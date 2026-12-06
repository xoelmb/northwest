"""Publish unchanged, credited preview bytes from pinned acquisition runs.

Prior batches must match the permanent receipts. New batch may be added only
after successful local acquisition and decode. No unknown-rights or arbitrary files.
"""
import argparse,json,shutil,sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"site"))
from verify_media import MEDIA,canonical,index_text,verify,verify_entry

def load(p): return json.loads(p.read_text(encoding="utf-8"))
def manifests(directory):
    found=sorted(directory.rglob("manifest.json"))
    assert found, f"No manifest in {directory}"
    return found
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--r013",type=Path,required=True)
    p.add_argument("--r014",type=Path,required=True)
    p.add_argument("--new",type=Path,required=True)
    a=p.parse_args()
    c=canonical();manifest=load(MEDIA/"manifest.json")
    collected={r["id"]:r for r in manifest["items"]}
    incoming={}
    for batch,folder,expected_count in [("R00-013",a.r013,11),("R00-014",a.r014,26)]:
        expected={r["id"]:r for r in load(ROOT/"analysis/visual_receipts"/(batch+".json"))["items"]}
        got={}
        for path in manifests(folder):
            for r in load(path)["items"]:
                assert r["status"]=="downloaded" and r["id"] not in got
                e=expected[r["id"]]
                assert all(r[k]==e[k] for k in ("sha256","bytes","file","attribution","license_url","source_page","requested_url"))
                got[r["id"]]=(r,path.parent)
        assert set(got)==set(expected) and len(got)==expected_count
        assert not set(incoming)&set(got)
        incoming.update(got)
    new=load(a.new/"manifest.json")
    ids=set(load(ROOT/"analysis/visual_batch_r015.json")["image_ids"])
    assert {r["id"] for r in new["items"]}==ids
    for r in new["items"]:
        if r["status"]=="downloaded":
            assert r["id"] not in incoming
            incoming[r["id"]]=(r,a.new)
    assert len(incoming)<=41
    prepared=[]
    for r,folder in incoming.values():
        f=verify_entry(r,c[r["id"]],folder)
        with Image.open(f) as im:
            im.load()
            assert im.format in {"JPEG","PNG"}
            width,height=im.size
        entry={k:r[k] for k in ("id","work_id","file","sha256","bytes","source_page","requested_url","final_url","attribution","license_url","rights_checked_on","downloaded_at","modifications")}
        entry.update(width=width,height=height,license_label=r.get("license_label"),visual_kind=r.get("visual_kind"))
        prepared.append((entry,f))
    for r,f in prepared:
        target=MEDIA/r["file"]
        target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():
            assert target.read_bytes()==f.read_bytes(),"Refusing to overwrite differing bytes"
        else: shutil.copyfile(f,target)
        collected[r["id"]]=r
    items=sorted(collected.values(),key=lambda r:r["id"])
    (MEDIA/"manifest.json").write_text(json.dumps({"version":1,"items":items},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (MEDIA/"index.js").write_text(index_text(items),encoding="utf-8")
    credits=["# Créditos das imaxes","","Each preview is individually licensed; these rights do not apply to the rest of the site. Wikimedia-served preview bytes, not original masters.",""]
    for r in items:
        credits.append(f"- [{r['id']}]({r['source_page']}) — {r['attribution']}; [{r.get('license_label') or 'License'}]({r['license_url']}); {r['modifications']}")
    (MEDIA/"CREDITS.md").write_text("\n".join(credits)+"\n",encoding="utf-8")
    verify()
    print("Preserved",len(items),"verified public previews; new batch successful",new["downloaded"],"of",new["requested"])
if __name__=="__main__":main()
