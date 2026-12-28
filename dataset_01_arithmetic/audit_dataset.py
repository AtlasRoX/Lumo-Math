from decimal import Decimal, getcontext
import json, gzip, math
from pathlib import Path
getcontext().prec=100
ROOT=Path(__file__).resolve().parent
def norm(x):
 d=Decimal(str(x))
 if d==0:return '0'
 if d==d.to_integral_value():return str(d.quantize(Decimal('1')))
 return format(d.normalize(),'f').rstrip('0').rstrip('.')
def check(r):
 a=Decimal(r['operand_a']); op=r['operator']; b=Decimal(r['operand_b']) if r.get('operand_b') else None; e=Decimal(r['answer'])
 if op=='+':x=a+b
 elif op=='-':x=a-b
 elif op=='*':x=a*b
 elif op=='/':x=a/b
 elif op=='%':
  assert a==a.to_integral_value() and b==b.to_integral_value() and b>0;x=Decimal(int(a)%int(b))
 elif op=='pow':x=Decimal(int(a)**int(b))
 elif op=='sqrt':
  n=int(a);rt=math.isqrt(n);assert rt*rt==n;x=Decimal(rt)
 elif op=='abs':x=abs(a)
 else:raise AssertionError(op)
 return Decimal(norm(x))==e
if __name__=='__main__':
 seen=set();bad=dup=total=0
 for p in sorted((ROOT/'data').glob('*.jsonl.gz')):
  with gzip.open(p, 'rt', encoding='utf-8') as f:
   local=set()
   for line in f:
    r=json.loads(line)
    total+=1;key=(r['operator'],r['operand_a'],r.get('operand_b'))
    if key in local:dup+=1
    if key in seen:dup+=1
    local.add(key);seen.add(key)
    if not check(r):bad+=1
 print({'rows':total,'bad_rows':bad,'duplicate_keys':dup})
 raise SystemExit(1 if bad or dup or total!=700000 else 0)
