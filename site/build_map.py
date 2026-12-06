"""Validate typed research map and export static data."""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read_records(t):
    return [json.loads(l) for l in (ROOT/"data/records"/(t+".jsonl")).read_text(encoding="utf-8").splitlines() if l.strip()]
def validate(m):
    nodes=m["nodes"]; by={n["id"]:n for n in nodes}
    assert len(by)==len(nodes), "Duplicate node ID"
    assert [n["id"] for n in nodes if n["parent"] is None]==["northwest"], "One root required"
    works={w["id"] for w in read_records("work") if w.get("evidence_status")!="lead"}
    images={i["work_id"] for i in read_records("image") if i.get("rights_status")=="cleared"}
    kinds={"root","period","theme","tradition","medium","style","school","institution","context","generation","movement","collective","place"}
    anchors=set()
    topics=[]
    for n in nodes:
        assert n["kind"] in kinds and n["label"] and n["scope"]
        assert type(n["order"]) is int
        seen={n["id"]}; p=n["parent"]
        while p is not None:
            assert p in by and p not in seen, "Broken or cyclic parent"
            seen.add(p);p=by[p]["parent"]
        for link in n.get("cross_links",[]):
            assert link in by and link!=n["id"], "Bad cross link"
        if "work_ids" not in n: continue
        topics.append(n)
        assert n["evidence_status"] in {"surveyed","lead"}
        assert n["evidence_status"]!="surveyed" or n["source_ids"], "Surveyed topic requires source"
        assert set(n["source_ids"])<=m["sources"].keys()
        assert set(n["work_ids"])<=works, "Unresolved/nonpublic work"
        assert n["parent"] in by and (by[n["parent"]].get("track") in {"chronological","transversal"} or "work_ids" in by[n["parent"]]), "Invalid topic parent"
        if "work_ids" in by[n["parent"]]:
            assert n.get("next_research_task") and n.get("priority") in {"high","normal","low"}, "Subtopic must have follow-up"
        assert len(set(n["work_ids"]))==len(n["work_ids"])
        for a in n["examples"]:
            assert a["status"]=="lead" and a["label"] and a["id"] not in anchors and a["id"] not in by
            anchors.add(a["id"])
    for s in m["sources"].values():
        assert s["url"].startswith("https://") and s["name"]
    linked={w for n in topics for w in n["work_ids"]}
    subtopics=[n for n in topics if "work_ids" in by[n["parent"]]]
    return {"first_level_topics":len(topics)-len(subtopics),"subtopics":len(subtopics),"subtopics_with_works":sum(bool(n["work_ids"]) for n in subtopics),"branches":sum(n["parent"]=="northwest" for n in nodes),"topics":len(topics),"examples":len(anchors),"sources":len(m["sources"]),"with_works":sum(bool(n["work_ids"]) for n in topics),"with_images":sum(bool(set(n["work_ids"])&images) for n in topics),"linked_works":len(linked),"unlinked_works":sorted(works-linked)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");args=p.parse_args()
    m=json.loads((ROOT/"research/atlas_map.json").read_text(encoding="utf-8"))
    report=validate(m)
    dest=ROOT/"docs/map-data.js";prefix="window.NORTHWEST_MAP = "
    if args.check:
        s=dest.read_text(encoding="utf-8").strip();assert s.startswith(prefix) and s.endswith(";")
        assert json.loads(s[len(prefix):-1])==m, "Map export out of date"
    else:
        dest.write_text(prefix+json.dumps(m,ensure_ascii=False,separators=(",",":"))+";\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
