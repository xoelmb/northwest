"""Bounded retrieval of individually reviewed Wikimedia Commons image references.
Downloads preview derivatives to staging; does not change public or canonical corpus.
"""
import argparse, datetime as dt, hashlib, json, time
from pathlib import Path
import urllib.parse, urllib.request, urllib.error

ROOT=Path(__file__).resolve().parents[1]
HOSTS={"commons.wikimedia.org","upload.wikimedia.org","thumb.wikimedia.org"}
MAX_BYTES=8*1024*1024
MAX_BATCH=15
def check_url(url, initial=False):
    u=urllib.parse.urlsplit(url)
    if u.scheme!="https" or u.hostname not in HOSTS or u.username or u.password or u.port not in (None,443):
        raise ValueError("Unapproved image host or scheme")
    if initial and (u.hostname!="commons.wikimedia.org" or not u.path.startswith("/wiki/Special:FilePath/")):
        raise ValueError("Only reviewed Commons FilePath references allowed")
class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        check_url(newurl)
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def kind(payload):
    if payload.startswith(b"\xff\xd8\xff"): return ".jpg"
    if payload.startswith(b"\x89PNG\r\n\x1a\n"): return ".png"
    raise ValueError("Unexpected image type")
def fetch(im,out):
    check_url(im["asset_url"],True)
    req=urllib.request.Request(im["asset_url"],headers={"User-Agent":"NORTHWEST-Atlas/0.1 (https://github.com/xoelmb/northwest; licensed visual research)","Accept":"image/jpeg,image/png"})
    opener=urllib.request.build_opener(Redirect())
    for attempt in range(2):
        try:
            with opener.open(req,timeout=18) as res:
                final_url=res.geturl();check_url(final_url)
                if res.headers.get_content_type() not in ("image/jpeg","image/png"):
                    raise ValueError("Unexpected content type: "+res.headers.get_content_type())
                payload=res.read(MAX_BYTES+1)
                if len(payload)>MAX_BYTES: raise ValueError("Image exceeds byte limit")
            break
        except urllib.error.HTTPError as ex:
            if attempt or ex.code not in (429,500,502,503,504): raise
            delay=ex.headers.get("Retry-After","3")
            if not delay.isdigit() or int(delay)>20: raise
            time.sleep(max(3,int(delay)))
        except urllib.error.URLError:
            if attempt: raise
            time.sleep(3)
    suffix=kind(payload)
    digest=hashlib.sha256(payload).hexdigest()
    filename=hashlib.sha256(im["id"].encode()).hexdigest()[:24]+suffix
    dest=out/"images"/filename
    tmp=dest.with_suffix(dest.suffix+".tmp");tmp.write_bytes(payload);tmp.replace(dest)
    return {"id":im["id"],"work_id":im["work_id"],"status":"downloaded","file":"images/"+filename,"sha256":digest,"bytes":len(payload),"source_page":im["url"],"requested_url":im["asset_url"],"final_url":final_url,"attribution":im["attribution"],"license_url":im["license_url"],"license_label":im.get("license_label"),"rights_checked_on":im["rights_checked_on"],"downloaded_at":dt.datetime.now(dt.timezone.utc).isoformat(),"visual_kind":im.get("visual_kind"),"modifications":"Wikimedia-served preview derivative; no further transformation."}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--batch",type=Path,default=ROOT/"analysis/visual_batch_r013.json")
    p.add_argument("--out",type=Path,default=ROOT/"staging/visual-r013")
    args=p.parse_args()
    ids=json.loads(args.batch.read_text(encoding="utf-8"))["image_ids"]
    assert isinstance(ids,list) and 0<len(ids)<=MAX_BATCH and len(ids)==len(set(ids)),"Bounded batch required"
    records={r["id"]:r for r in map(json.loads,(ROOT/"data/records/image.jsonl").read_text(encoding="utf-8").splitlines())}
    chosen=[records[i] for i in ids]
    for r in chosen:
        assert r.get("rights_status")=="cleared" and all(r.get(k) for k in ("asset_url","url","work_id","attribution","license_url","rights_checked_on")),"Rights record incomplete"
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/"images").mkdir(exist_ok=True)
    results=[]
    for im in chosen:
        try: result=fetch(im,args.out)
        except Exception as ex: result={"id":im["id"],"status":"failed","error":str(ex),"source_page":im["url"]}
        results.append(result)
        print(json.dumps(result,ensure_ascii=False),flush=True)
        time.sleep(1.5)
    summary={"requested":len(chosen),"downloaded":sum(r["status"]=="downloaded" for r in results),"failed":sum(r["status"]=="failed" for r in results),"items":results}
    (args.out/"manifest.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Downloaded",summary["downloaded"],"of",summary["requested"],flush=True)
    return 0 if summary["failed"]==0 else 1
if __name__=="__main__": raise SystemExit(main())
