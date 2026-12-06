"""Bounded acquisition of two verified open-data distributions.
Raw downloads and row snapshots stay in ignored staging, never canonical.
"""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import time
import urllib.request
import urllib.error
import urllib.parse
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "pipelines/providers.json").read_text())
APPROVED_URLS = frozenset(url for p in CONFIG["datasets"]
                         for url in [p["url"], *p.get("redirect_urls", [])])
class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)
def check_url(url):
    p = urllib.parse.urlsplit(url)
    if p.scheme != "https" or url not in APPROVED_URLS or p.username or p.password or p.port not in (None,443):
        raise ValueError(f"Unapproved download URL: {url}")
def fetch(provider, out, refresh=False):
    check_url(provider["url"])
    path = out / (provider["id"] + "." + provider["kind"])
    receipt = out / (provider["id"] + ".receipt.json")
    if path.exists() and receipt.exists() and not refresh:
        saved = json.loads(receipt.read_text())
        if saved["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest():
            return path, saved
    opener = urllib.request.build_opener(SafeRedirect())
    req = urllib.request.Request(provider["url"], headers={"User-Agent":"NORTHWEST-research/0.1 (github.com/xoelmb/northwest)"})
    for attempt in range(3):
        try:
            with opener.open(req, timeout=25) as r:
                check_url(r.geturl())
                payload = r.read(provider["max_bytes"] + 1)
                if len(payload) > provider["max_bytes"]:
                    raise ValueError("Download exceeds configured byte limit")
            break
        except urllib.error.HTTPError as ex:
            if ex.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
            delay = ex.headers.get("Retry-After")
            if delay is not None and (not delay.isdigit() or int(delay) > 30):
                raise
            time.sleep(max(2 ** attempt, int(delay or 0)))
        except urllib.error.URLError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
    import io
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        if sum(x.file_size for x in z.infolist()) > 60_000_000:
            raise ValueError("Expanded spreadsheet exceeds limit")
        required = "content.xml" if provider["kind"] == "ods" else "xl/workbook.xml"
        if required not in z.namelist():
            raise ValueError("Unexpected spreadsheet format")
    meta = {**provider,"sha256":hashlib.sha256(payload).hexdigest(),"bytes":len(payload),
            "downloaded_at":dt.datetime.now(dt.timezone.utc).isoformat(),"final_url":r.geturl()}
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(payload)
    tmp.replace(path)
    receipt.write_text(json.dumps(meta, indent=2))
    return path, meta

def snapshot(path, meta, out):
    import pandas as pd
    sheets = pd.read_excel(path, sheet_name=None, header=None, dtype=str, keep_default_na=False,
                           engine="odf" if meta["kind"]=="ods" else "openpyxl")
    summary = []
    dest = out / (meta["id"] + ".rows.jsonl")
    tmp = dest.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for name, sheet in sheets.items():
            n = 0
            samples = []
            for index, row in enumerate(sheet.itertuples(index=False, name=None), 1):
                cells = [str(x) for x in row]
                if not any(x.strip() for x in cells):
                    continue
                while cells and not cells[-1].strip():
                    cells.pop()
                n += 1
                if len(samples) < 3:
                    # Only cell occupancy, not values; do not expose addresses or private details in logs.
                    samples.append({"row":index,"nonempty_cells":sum(bool(x.strip()) for x in cells)})
                record = {"provider":meta["id"],"snapshot_sha256":meta["sha256"],
                          "sheet":name,"row":index,"cells":cells,"status":"raw_unmapped"}
                f.write(json.dumps(record,ensure_ascii=False)+"\n")
            summary.append({"sheet":name,"nonempty_rows_including_headers":n,"columns":int(sheet.shape[1]),"sample_shape":samples})
    tmp.replace(dest)
    return summary

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=ROOT/"staging/open-data")
    p.add_argument("--refresh",action="store_true")
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    results=[]
    for provider in CONFIG["datasets"]:
        try:
            path, meta = fetch(provider,args.out,args.refresh)
            result={"provider":provider["id"],"status":"downloaded","sha256":meta["sha256"],"bytes":meta["bytes"],"sheets":snapshot(path,meta,args.out)}
        except Exception as ex:
            result={"provider":provider["id"],"status":"failed","error":str(ex)}
        results.append(result)
        print(json.dumps(result,ensure_ascii=False),flush=True)
    (args.out/"summary.json").write_text(json.dumps(results,indent=2,ensure_ascii=False))
    return 0 if all(r["status"]=="downloaded" for r in results) else 1
if __name__=="__main__":
    raise SystemExit(main())
