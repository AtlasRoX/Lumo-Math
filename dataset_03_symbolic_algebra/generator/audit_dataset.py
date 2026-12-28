import gzip,json,sys
from collections import Counter
seen=set(); c=Counter(); bad=[]
for p in sys.argv[1:]:
 with gzip.open(p,"rt",encoding="utf-8") as f:
  for line in f:
   r=json.loads(line); i=r["id"]
   if i in seen: bad.append((i,"duplicate_id"))
   seen.add(i); c[r["task"]]+=1
   if not r.get("problem"): bad.append((i,"empty_problem"))
print(json.dumps({"rows":len(seen),"errors":len(bad),"tasks":c},default=dict,indent=2))
if bad: print(bad[:20]); raise SystemExit(1)
