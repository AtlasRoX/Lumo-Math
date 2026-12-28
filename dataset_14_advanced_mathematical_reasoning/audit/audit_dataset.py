import gzip,json,sys
for p in sys.argv[1:]:
 n=bad=0
 with gzip.open(p,"rt") as f:
  for line in f:
   n+=1
   try:
    x=json.loads(line); assert x["input"]["latex"] and len(x["reasoning"]["steps"])>=3
   except: bad+=1
 print(p,n,bad)
