import json, gzip
from pathlib import Path
r=Path(__file__).resolve().parents[1]
files = sorted((r/"data").glob("*.jsonl.gz")) or sorted((r/"data").glob("*.jsonl"))
for p in files:
 n=0;ids=set()
 opener = gzip.open if p.name.endswith(".gz") else open
 with opener(p, "rt", encoding="utf8") as f:
  for line in f:
   x=json.loads(line);n+=1;ids.add(x["id"]);assert x["problem"] and x["answer"] and x["steps"]
 print(p.name, n, "rows", "unique", n==len(ids))
