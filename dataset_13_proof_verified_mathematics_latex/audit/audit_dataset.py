import gzip,json,sys
for p in sys.argv[1:]:
 n=bad=0
 with gzip.open(p,'rt',encoding='utf-8') as f:
  for line in f:
   n+=1
   try:
    r=json.loads(line);assert 'latex' in r['input'];assert 'lean4_statement' in r['input']
   except:bad+=1
 print(p,n,bad)
