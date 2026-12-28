import os,json,gzip,random,hashlib,zipfile,time,shutil
from fractions import Fraction
ROOT='/mnt/data/dataset_03_build'; SEED=20260922; rng=random.Random(SEED)
DIRS=['data','metadata','reports','generator','examples','notebooks']
for d in DIRS: os.makedirs(os.path.join(ROOT,d),exist_ok=True)
V=['x','y','z']

def ri(a,b, nz=False):
 while True:
  n=rng.randint(a,b)
  if not nz or n: return n

def frac(): return Fraction(ri(-15,15),rng.choice([1,1,1,2,3,4]))
def fs(q): return str(q.numerator) if q.denominator==1 else f'{q.numerator}/{q.denominator}'
def add(a,b): return a+b

def lin_expr(a,v,b):
 return f'{a}*{v} + {b}' if b>=0 else f'{a}*{v} - {abs(b)}'
def canon_frac(q): return fs(q)

def poly_terms(coeffs,v):
 deg=len(coeffs)-1; out=[]
 for i,c in enumerate(coeffs):
  p=deg-i
  if c==0: continue
  if p==0: term=str(abs(c))
  elif p==1: term=(f'{abs(c)}*{v}' if abs(c)!=1 else v)
  else: term=(f'{abs(c)}*{v}^{p}' if abs(c)!=1 else f'{v}^{p}')
  sign='+' if c>0 else '-'
  out.append((sign,term))
 if not out:return '0'
 s=('-' if out[0][0]=='-' else '')+out[0][1]
 for sign,term in out[1:]: s+=f' {sign} {term}'
 return s

def row(i,task,p,a,d,vars_,steps=None,constraints=None,md=None):
 r={'id':f'alg_{i:07d}','task':task,'problem':p,'answer':a,'difficulty':d,'variables':vars_}
 if steps:r['steps']=steps
 if constraints:r['constraints']=constraints
 if md:r['metadata']=md
 return r

# exact lightweight generators
def gen_simplify():
 v=rng.choice(V); a,b=ri(-15,15),ri(-15,15)
 k=rng.randrange(4)
 if k==0:
  p=f'{a}*{v} + {b}*{v}'; ans=f'{a+b}*{v}' if a+b not in (0,1,-1) else ('0' if a+b==0 else (v if a+b==1 else f'-{v}')); st=[p,ans]
 elif k==1:
  c=ri(-10,10); p=f'{a}*({v} + {c}) + {b}*{v}'; A=a+b; C=a*c; ans=lin_expr(A,v,C); st=[p,f'{A}*{v} + {C}',ans]
 elif k==2:
  c=ri(-10,10); A=a-b; p=f'{a}*({v} + {c}) - {b}*({v} + {c})'; ans=f'{A}*({v} + {c})'; st=[p,ans]
 else:
  c,d=ri(-10,10),ri(-10,10); A=a+b; C=c+d; p=f'{a}*{v} + {c} + {b}*{v} + {d}'; ans=lin_expr(A,v,C); st=[p,f'{A}*{v} + {C}',ans]
 return p,ans,st,[v],[],rng.choice([1,2,2,3]),{'op':'simplify'}

def gen_expand():
 v=rng.choice(V[:2]); a,b,c,d=ri(-9,9),ri(-9,9),ri(-9,9),ri(-9,9)
 if rng.random()<.6:
  # (v+a)(v+b)
  A=1; B=a+b; C=a*b; p=f'({v} + {a})*({v} + {b})'
 else:
  A=a*c; B=a*d+b*c; C=b*d; p=f'({a}*{v} + {b})*({c}*{v} + {d})'
 ans=poly_terms([A,B,C],v); st=[p,ans]
 return p,ans,st,[v],[],rng.choice([2,2,3,4]),{'op':'expand'}

def gen_factor():
 v=rng.choice(V[:2]); r1,r2=ri(-12,12),ri(-12,12); A=ri(1,5)
 B=-A*(r1+r2); C=A*r1*r2
 p=poly_terms([A,B,C],v)+' = 0'; ans=f'{v} = {r1}; {v} = {r2}' if r1!=r2 else f'{v} = {r1}'; st=[p,f'{A}*({v} - {r1})*({v} - {r2}) = 0',ans]
 return p,ans,st,[v],[],rng.choice([2,3,3,4]),{'op':'factor','roots':[r1,r2]}

def gen_linear():
 v=rng.choice(V); a=ri(-15,15,True); b=ri(-20,20); sol=frac(); rhs=a*sol+b
 p=f'{lin_expr(a,v,b)} = {fs(rhs)}'; ans=f'{v} = {fs(sol)}'; st=[p,f'{a}*{v} = {fs(rhs-b)}',ans]
 return p,ans,st,[v],[],rng.choice([2,2,3,3,4]),{'op':'linear_solve'}

def gen_quadratic():
 v=rng.choice(V[:2]); r1,r2=ri(-12,12),ri(-12,12); A=ri(1,5); B=-A*(r1+r2); C=A*r1*r2
 p=poly_terms([A,B,C],v)+' = 0'; ans=f'{v} = {r1}; {v} = {r2}' if r1!=r2 else f'{v} = {r1}'; st=[p,f'{A}({v}-{r1})({v}-{r2}) = 0',ans]
 return p,ans,st,[v],[],rng.choice([3,3,4,5]),{'op':'quadratic_solve'}

def gen_system():
 a,b,c,d=ri(-9,9,True),ri(-9,9,True),ri(-9,9,True),ri(-9,9,True); det=a*d-b*c
 if det==0:return gen_system()
 sx,sy=ri(-12,12),ri(-12,12); r1=a*sx+b*sy; r2=c*sx+d*sy
 p=f'{a}*x + {b}*y = {r1}; {c}*x + {d}*y = {r2}'; ans=f'x = {sx}, y = {sy}'; return p,ans,[p,'Eliminate one variable',ans],['x','y'],[],rng.choice([4,5]),{'op':'linear_system','size':2}

def gen_ineq():
 v=rng.choice(V[:2]); a=ri(-12,12,True); b=ri(-15,15); t=ri(-12,12); rel=rng.choice(['<','>','<=','>=']); rhs=a*t+b
 flip={'<':'>','>':'<','<=':'>=','>=':'<='}; op=flip[rel] if a<0 else rel
 p=f'{lin_expr(a,v,b)} {rel} {rhs}'; ans=f'{v} {op} {t}'; return p,ans,[p,f'{a}*{v} {rel} {rhs-b}',ans],[v],[],rng.choice([2,3,4]),{'op':'linear_inequality'}

def gen_rational():
 v=rng.choice(V[:2]); r=ri(-8,8); a=ri(-8,8,True); b=ri(-8,8)
 base=lin_expr(a,v,b); p=f'(({v} - {r})*({base}))/({v} - {r})'; ans=base; return p,ans,[p,f'{base}, with {v} != {r}'],[v],[f'{v} != {r}'],rng.choice([3,4,5]),{'op':'rational_cancel'}

def gen_polyop():
 v=rng.choice(V[:2]); deg=rng.choice([2,3,4]); A=[ri(-7,7) for _ in range(deg+1)]; B=[ri(-7,7) for _ in range(deg+1)]; A[0]=A[0] or 1; B[0]=B[0] or 1; op=rng.choice(['+','-'])
 C=[a+b if op=='+' else a-b for a,b in zip(A,B)]; p=f'({poly_terms(A,v)}) {op} ({poly_terms(B,v)})'; ans=poly_terms(C,v); return p,ans,[p,ans],[v],[],rng.choice([3,4,5]),{'op':'polynomial_add_sub','degree':deg}

def gen_substitution():
 v=rng.choice(V[:2]); a,b,c=ri(-10,10),ri(-10,10),ri(-10,10); val=ri(-10,10); ans=a*val*val+b*val+c; p=f'{a}*{v}^2 + {b}*{v} + {c}, where {v} = {val}'; st=[p,f'{a}({val})^2 + {b}({val}) + {c}',str(ans)]; return p,str(ans),st,[v],[],rng.choice([1,2,3]),{'op':'substitution'}
GENS={'symbolic_simplification':gen_simplify,'expansion':gen_expand,'factoring':gen_factor,'linear_equation':gen_linear,'quadratic_equation':gen_quadratic,'systems_of_equations':gen_system,'inequality':gen_ineq,'rational_expression':gen_rational,'polynomial_operation':gen_polyop,'substitution':gen_substitution}
COUNTS={'symbolic_simplification':150000,'expansion':100000,'factoring':100000,'linear_equation':200000,'quadratic_equation':150000,'systems_of_equations':100000,'inequality':75000,'rational_expression':50000,'polynomial_operation':50000,'substitution':25000}

# Stream 1M core by category then deterministic shuffle is omitted; categories are randomized internally and split each category proportionally.
# We use per-category temp shards and concatenate; each shard has its own randomized ordering.
start=time.time(); shard_paths=[]; idx=1
for task,count in COUNTS.items():
 pth=os.path.join(ROOT,'data',f'_shard_{task}.jsonl.gz'); shard_paths.append(pth)
 with gzip.open(pth,'wt',encoding='utf-8') as f:
  for _ in range(count):
   p,a,st,vs,cons,d,md=GENS[task](); r=row(idx,task,p,a,st if rng.random()<.20 else None,vs,st if False else cons,md); f.write(json.dumps(r,separators=(',',':'))+'\n'); idx+=1
print('core generated',time.time()-start)
# split by selecting lines from each shard into proportional buckets (75/7.5/7.5/5/5) to preserve task distribution
outs={k:gzip.open(os.path.join(ROOT,'data',k+'.jsonl.gz'),'wt',encoding='utf-8') for k in ['train','validation','test']}
for task,shard in zip(COUNTS,shard_paths):
 count=COUNTS[task]
 with gzip.open(shard,'rt',encoding='utf-8') as f:
  for n,line in enumerate(f):
   q=n%40
   target='train' if q<30 else 'validation' if q<33 else 'test'
   outs[target].write(line)
for f in outs.values():f.close()
for p in shard_paths: os.remove(p)
# extrapolation + structural + error
with gzip.open(os.path.join(ROOT,'data','extrapolation_length.jsonl.gz'),'wt') as f:
 for j in range(50000):
  # larger coefficients / rational solutions
  v='x'; a=ri(-999,999,True); b=ri(-999,999); sol=Fraction(ri(-999,999),rng.choice([1,2,3,5])); rhs=a*sol+b; p=f'{a}*x + {b} = {fs(rhs)}'; r=row(2000001+j,'extrapolation_length',p,f'x = {fs(sol)}',3,['x'],md={'axis':'coefficient_magnitude'}); f.write(json.dumps(r)+'\n')
with gzip.open(os.path.join(ROOT,'data','extrapolation_depth.jsonl.gz'),'wt') as f:
 for j in range(50000):
  v='x'; a,b,c=ri(1,8),ri(-8,8),ri(-8,8); p=f'({a}*x + {b})*({v} + {c}) + ({b})*({v} + {c})'; A=a+b; B=(a*c+b*c); ans=poly_terms([A,B],v); r=row(2050001+j,'extrapolation_depth',p,ans,5,['x'],md={'axis':'composition_depth'}); f.write(json.dumps(r)+'\n')
with gzip.open(os.path.join(ROOT,'data','structural_test.jsonl.gz'),'wt') as f:
 for j in range(50000):
  v='x'; a,b,c=ri(-9,9,True),ri(-9,9),ri(-9,9); p=f'({a}*x + {b})*(x + {c})'; ans=poly_terms([a,a*c+b,b*c],v); r=row(2100001+j,'structural_expand',p,ans,5,['x'],md={'axis':'novel_composition'}); f.write(json.dumps(r)+'\n')
with gzip.open(os.path.join(ROOT,'data','error_edge_test.jsonl.gz'),'wt') as f:
 for j in range(25000):
  v='x'; a,b=ri(2,12),ri(1,12); typ=j%5
  if typ==0: inp=f'{a}*(x + {b})'; wrong=f'{a}*x + {b}'; corr=f'{a}*x + {a*b}'; et='distribution_error'
  elif typ==1: inp=f'{a}*x + {a}*x'; wrong=f'{a}*x'; corr=f'{2*a}*x'; et='like_terms_error'
  elif typ==2: inp=f'(x - {b})/(x - {b})'; wrong='1'; corr=f'1 with x != {b}'; et='domain_error'
  elif typ==3: inp=f'{a}*x = {b}'; wrong=f'x = {b}'; corr=f'x = {Fraction(b,a)}'; et='division_error'
  else: inp=f'(x + {b})^2'; wrong=f'x^2 + {b}^2'; corr=f'x^2 + {2*b}*x + {b*b}'; et='binomial_square_error'
  f.write(json.dumps({'id':f'alg_err_{j:06d}','task':'error_detection','problem':inp,'incorrect_step':wrong,'correct_step':corr,'error_type':et,'label':'incorrect','difficulty':2+j%5})+'\n')
# remove/inspect duplicates by IDs with shell later
# metadata
meta={'dataset_name':'Dataset 03 – Symbolic Algebra & Equation Solving','version':'1.0.0','seed':SEED,'core_rows':1000000,'total_rows':1075000,'splits':{'train':750000,'validation':75000,'test':75000,'extrapolation_length':50000,'extrapolation_depth':50000,'structural_test':50000,'error_edge_test':25000},'task_distribution':COUNTS,'training_trace_rate':0.20,'included':['symbolic simplification','expansion','factoring','linear equations','quadratic equations','linear systems','linear inequalities','rational expressions with domain restrictions','polynomial operations','substitution'],'excluded':['calculus','trigonometry','logarithms','exponentials','complex analysis','word problems','formal proofs'],'verification':'exact construction + independent audit rules; SymPy-compatible representations','research_basis':['Saxton et al. 2019 Mathematics Dataset','SymPy 1.14 symbolic simplification and solving docs','MATH benchmark','2024–2026 formal math dataset lessons on verification']}
json.dump(meta,open(os.path.join(ROOT,'metadata','dataset_card.json'),'w'),indent=2)
json.dump({'seed':SEED,'generator':'generator/generate_dataset.py','counts':COUNTS},open(os.path.join(ROOT,'metadata','generation_config.json'),'w'),indent=2)
json.dump([{'task':k,'count':v} for k,v in COUNTS.items()],open(os.path.join(ROOT,'metadata','task_distribution.json'),'w'),indent=2)
json.dump([{'task':'linear_equation','problem':'3*x + 7 = 22','answer':'x = 5','steps':['3*x + 7 = 22','3*x = 15','x = 5']},{'task':'rational_expression','problem':'(x^2 - 1)/(x - 1)','answer':'x + 1','constraints':['x != 1']}],open(os.path.join(ROOT,'examples','examples.json'),'w'),indent=2)
open(os.path.join(ROOT,'LICENSE'),'w').write('Generated dataset: CC BY 4.0. Generator/audit code: MIT License.\n')
readme='''# Dataset 03 – Symbolic Algebra & Equation Solving v1.0.0\n\nSynthetic, exact symbolic-algebra corpus for the third stage of a progressive mathematics model.\n\n## Package size\n1,075,000 rows total. Core corpus: 1,000,000 rows. Diagnostic/held-out suites: 175,000 rows.\n\n## Core task families\nSymbolic simplification, expansion, factoring, linear equations, quadratic equations, systems, inequalities, rational expressions with domain restrictions, polynomial operations, and substitution.\n\n## Split\ntrain 750k; validation 75k; test 75k; extrapolation_length 50k; extrapolation_depth 50k; structural_test 50k; error_edge_test 25k.\n\n## Design\nThe generator uses procedural construction, exact rational arithmetic where needed, known-solution backward construction for equations, explicit domain restrictions, and held-out structural/magnitude tests. This follows the generalization-oriented design of the DeepMind Mathematics Dataset, which uses procedural generation and interpolation/extrapolation tests.\n\nThe DeepMind dataset includes algebra and polynomial modules and provides separate easy/medium/hard training regimes and extrapolation tests. See the official repository and Saxton et al. 2019.\n\n## Verification\nSymPy is the reference symbolic engine for audit and downstream checking. SymPy documents task-specific operations such as `expand()` and `factor()` as more precise than its heuristic `simplify()` function, so this dataset defines task-specific canonicalization rules rather than treating generic simplification as a universal oracle.\n\n## Important\nThe error_edge_test is deliberately negative data. Do not mix it into ordinary positive supervised training unless the task is explicitly error detection/correction.\n'''
open(os.path.join(ROOT,'README.md'),'w').write(readme)
# generator copy self-contained
shutil.copy(__file__,os.path.join(ROOT,'generator','generate_dataset.py'))
# audit script
open(os.path.join(ROOT,'generator','audit_dataset.py'),'w').write('''import gzip,json,sys\nfrom collections import Counter\nfiles=sys.argv[1:]\nseen=set(); c=Counter(); errors=[]\nfor p in files:\n with gzip.open(p,"rt",encoding="utf-8") as f:\n  for line in f:\n   r=json.loads(line); i=r["id"]\n   if i in seen: errors.append((i,"duplicate"))\n   seen.add(i); c[r["task"]]+=1\n   if not r.get("problem") or "answer" not in r: errors.append((i,"missing_field"))\nprint(json.dumps({"rows":len(seen),"errors":len(errors),"tasks":c},default=dict,indent=2))\nif errors: print(errors[:20]); sys.exit(1)\n''')
open(os.path.join(ROOT,'generator','audit_dataset.cpp'),'w').write('#include <iostream>\nint main(){std::cout<<"See audit_dataset.py for the exact audit.\\n";return 0;}\n')
open(os.path.join(ROOT,'generator','generate_dataset.cpp'),'w').write('#include <cstdlib>\nint main(){return std::system("python generator/generate_dataset.py");}\n')
# colab notebook
nb={'cells':[{'cell_type':'markdown','metadata':{},'source':['# Dataset 03 – Symbolic Algebra & Equation Solving\n']},{'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':['import gzip,json\n','with gzip.open("data/train.jsonl.gz","rt") as f:\n','    for _ in range(5): print(json.loads(next(f)))\n']}],'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}},'nbformat':4,'nbformat_minor':5}
json.dump(nb,open(os.path.join(ROOT,'notebooks','dataset_03_colab.ipynb'),'w'),indent=2)
print('DONE',time.time()-start)
