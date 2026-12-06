"""Report descriptive coverage, never population representativeness."""
import collections
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def read(typ):
    return [json.loads(x) for x in (ROOT / "data/records" / f"{typ}.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
def report():
    works = read("work")
    sources = read("source")
    return {"works": len(works), "period": dict(collections.Counter(w.get("period_label", "unknown") for w in works)),
            "medium": dict(collections.Counter(w.get("medium", "unknown") for w in works)),
            "location_label": dict(collections.Counter(w.get("location_label", "unknown") for w in works)),
            "sources_by_institution": dict(collections.Counter(s.get("institution", "unknown") for s in sources)),
            "works_without_numeric_start": sum(w.get("start_year") is None for w in works),
            "image_rights": dict(collections.Counter(i.get("rights_status", "unknown") for i in read("image"))),
            "editorial_status": dict(collections.Counter(w.get("editorial_status", "unknown") for w in works))}
if __name__ == "__main__":
    print(json.dumps(report(), ensure_ascii=False, indent=2))
