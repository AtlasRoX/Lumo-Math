#!/usr/bin/env python3
import gzip,json,sys
REQ={"id","task","domain","skill","split","difficulty","input","reasoning","verification","latex","quality"}
for p in sys.argv[1:]:
 n=bad=0
 with gzip.open(p,"rt",encoding="utf-8") as f:
  for line in f:
   n+=1
   try:
    r=json.loads(line); assert REQ<=set(r); assert r["input"]["latex"] and r["latex"]["solution"]; assert r["reasoning"]["derivation_steps"]
   except: bad+=1
 print(p,n,bad)
