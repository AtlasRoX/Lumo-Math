#!/usr/bin/env python3
from __future__ import annotations
import csv, os, random, re
from fractions import Fraction

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA=os.path.join(ROOT,'data'); DIAG=os.path.join(ROOT,'diagnostics'); os.makedirs(DIAG,exist_ok=True)
SEED=20260922
FIELDS=['id','expression','result','exact_result','difficulty','operation_count','ast_depth','max_operand_digits','has_parentheses','parenthesis_depth','has_decimal','has_division','has_modulo','has_negative','has_power','has_sqrt','has_abs','precedence_sensitive','primary_operation','generation_seed','ast_hash']
DF=FIELDS+['diagnostic_type','pair_id','paired_expression','pair_role']

TOKEN=re.compile(r'\s*(sqrt|abs|\d+(?:\.\d+)?|[()+\-*/%^])')

class Node:
    def __init__(self,op,left=None,right=None,value=None,literal=None): self.op,self.left,self.right,self.value,self.literal=op,left,right,value,literal

def parse(s):
    toks=[]; p=0
    while p<len(s):
        m=TOKEN.match(s,p)
        if not m: raise ValueError('bad token')
        toks.append(m.group(1)); p=m.end()
    i=0
    def expression(): return add()
    def add():
        nonlocal i
        n=mul()
        while i<len(toks) and toks[i] in ('+','-'):
            op=toks[i];i+=1;n=Node(op,n,mul())
        return n
    def mul():
        nonlocal i
        n=unary()
        while i<len(toks) and toks[i] in ('*','/','%'):
            op=toks[i];i+=1;n=Node(op,n,unary())
        return n
    def unary():
        nonlocal i
        if i<len(toks) and toks[i]=='-':i+=1;return Node('neg',unary())
        return power()
    def power():
        nonlocal i
        n=atom()
        if i<len(toks) and toks[i]=='^':
            i+=1;n=Node('^',n,unary())
        return n
    def atom():
        nonlocal i
        t=toks[i]
        if t=='(':
            i+=1;n=expression()
            if toks[i]!=')':raise ValueError('paren')
            i+=1;return n
        if t in ('sqrt','abs'):
            op=t;i+=1
            if toks[i]!='(':raise ValueError('fnparen')
            i+=1;n=expression()
            if toks[i]!=')':raise ValueError('fnclose')
            i+=1;return Node(op,left=n)
        i+=1
        if '.' in t:
            whole,frac=t.split('.');den=10**len(frac);v=Fraction(int(whole)*den+int(frac),den)
        else:v=Fraction(int(t))
        return Node('const',value=v,literal=t)
    n=expression()
    if i!=len(toks):raise ValueError('trailing')
    return n

def ev(n):
    if n.op=='const':return n.value
    if n.op=='neg':return -ev(n.left)
    if n.op=='abs':return abs(ev(n.left))
    if n.op=='sqrt':
        v=ev(n.left)
        if v.numerator<0:raise ValueError('negative sqrt')
        rn=int(v.numerator**0.5); rd=int(v.denominator**0.5)
        while (rn+1)*(rn+1)<=v.numerator:rn+=1
        while rn*rn>v.numerator:rn-=1
        while (rd+1)*(rd+1)<=v.denominator:rd+=1
        while rd*rd>v.denominator:rd-=1
        if rn*rn!=v.numerator or rd*rd!=v.denominator:raise ValueError('nonsquare')
        return Fraction(rn,rd)
    a,b=ev(n.left),ev(n.right)
    if n.op=='+':return a+b
    if n.op=='-':return a-b
    if n.op=='*':return a*b
    if n.op=='/':
        if b==0:raise ValueError('div0')
        return a/b
    if n.op=='%':
        if a.denominator!=1 or b.denominator!=1 or b<=0:raise ValueError('mod')
        return Fraction(int(a)%int(b))
    if n.op=='^':
        if b.denominator!=1 or not 0<=b<=6 or (a==0 and b==0):raise ValueError('pow')
        return a**int(b)
    raise ValueError(n.op)

def stats(n):
    e=serialize(n);ops=count_ops(n);d=depth(n);mx=1;cur=pmax=0; flags={k:0 for k in ['decimal','division','modulo','negative','power','sqrt','abs']}
    def walk(x):
        nonlocal mx
        if x.op=='const':
            mx=max(mx,len(str(abs(x.value.numerator))),len(str(x.value.denominator)))
            if '.' in x.literal:flags['decimal']=1
            return
        flags[{'/':'division','%':'modulo','neg':'negative','^':'power','sqrt':'sqrt','abs':'abs'}.get(x.op,x.op)]=1 if x.op in ('/','%','neg','^','sqrt','abs') else flags.get(x.op,0)
        if x.left:walk(x.left)
        if x.right:walk(x.right)
    walk(n)
    for c in e:
        if c=='(':cur+=1;pmax=max(pmax,cur)
        elif c==')':cur-=1
    return e,ops,d,mx,int('(' in e),pmax,flags,int('(' in e and any(o in e for o in [' * ',' / ',' % ']) and any(o in e for o in [' + ',' - ']))

def count_ops(n):return 0 if n.op=='const' else 1+count_ops(n.left)+(count_ops(n.right) if n.right else 0)
def depth(n):return 0 if n.op=='const' else 1+max(depth(n.left),depth(n.right) if n.right else 0)
def serialize(n):
    if n.op=='const':return n.literal
    if n.op=='neg':
        s=serialize(n.left)
        return '-'+(('('+s+')') if n.left.op not in ('const','neg','^','sqrt','abs') else s)
    if n.op in ('sqrt','abs'):return f'{n.op}({serialize(n.left)})'
    p={'+' :10,'-':10,'*':20,'/':20,'%':20,'^':40}[n.op]
    l=serialize(n.left);r=serialize(n.right)
    if n.left.op!='const' and {'+' :10,'-':10,'*':20,'/':20,'%':20,'^':40,'neg':30,'sqrt':50,'abs':50,'const':60}[n.left.op]<=p:l='('+l+')'
    if n.right.op!='const' and {'+' :10,'-':10,'*':20,'/':20,'%':20,'^':40,'neg':30,'sqrt':50,'abs':50,'const':60}[n.right.op]<=p:r='('+r+')'
    return f'{l} {n.op} {r}'

def result(v):
    if v.denominator == 1:
        return str(v.numerator)
    d = v.denominator
    t = d
    p2 = p5 = 0
    while t % 2 == 0:
        t //= 2; p2 += 1
    while t % 5 == 0:
        t //= 5; p5 += 1
    if t == 1:
        # Exact finite decimal formatting; never route labels through float.
        scale = max(p2, p5)
        scaled = v * (10 ** scale)
        if scaled.denominator == 1:
            n = scaled.numerator
            sign = '-' if n < 0 else ''
            digits = str(abs(n)).zfill(scale + 1)
            if scale == 0:
                return sign + digits
            whole = digits[:-scale] or '0'
            frac = digits[-scale:].rstrip('0')
            return sign + whole + ('.' + frac if frac else '')
    return f'{v.numerator}/{v.denominator}'

def row(expr,rid,seed,diag,pair='',paired='',role=''):
    n=parse(expr);v=ev(n);e,o,d,md,hp,pd,f,ps=stats(n);diff='L1' if o==1 else ('L2' if o<=3 else ('L3' if o<=4 else ('L4' if o<=7 else 'L5')))
    ah=__import__('hashlib').sha256(ast_repr(n).encode()).hexdigest()[:16]
    base=[rid,expr,result(v),f'{v.numerator}/{v.denominator}',diff,o,d,md,hp,pd,f['decimal'],f['division'],f['modulo'],f['negative'],f['power'],f['sqrt'],f['abs'],ps,n.op,seed,ah]
    return base+[diag,pair,paired,role]

def ast_repr(n):
    if n.op=='const':return f'const:{n.literal}[,]'
    return f'{n.op}:'+ '[' + (ast_repr(n.left) if n.left else '') + ',' + (ast_repr(n.right) if n.right else '') + ']'

def write_diag(path, rows):
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(DF);w.writerows(rows)

def main():
    main_expr=set()
    for fn in ['train.csv','validation.csv','test.csv','extrapolation_length.csv','extrapolation_depth.csv']:
        with open(os.path.join(DATA,fn),encoding='utf-8') as f:
            r=csv.DictReader(f)
            for x in r: main_expr.add(x['expression'])

    rng=random.Random(SEED+900)
    used=set()

    def fresh(expr):
        if expr in main_expr or expr in used:
            return False
        used.add(expr)
        return True

    # 5,000 precedence pairs. Use a larger numeric band than the main corpus.
    rows=[]; pid=0
    while pid<5000:
        a,b,c=[rng.randint(10000,99999) for _ in range(3)]
        o1=rng.choice(['+','-']); o2=rng.choice(['*','/'])
        if o2=='/' and c==0: continue
        e1=f'{a} {o1} {b} {o2} {c}'
        e2=f'({a} {o1} {b}) {o2} {c}'
        try:
            if ev(parse(e1))==ev(parse(e2)): continue
            if not (fresh(e1) and fresh(e2)):
                used.discard(e1); used.discard(e2); continue
            rows += [
                row(e1,f'prec_{pid*2+1:05d}',SEED+90000+pid*2,'precedence_pair',f'P{pid:05d}',e2,'unparenthesized'),
                row(e2,f'prec_{pid*2+2:05d}',SEED+90000+pid*2+1,'precedence_pair',f'P{pid:05d}',e1,'parenthesized')
            ]
            pid+=1
        except Exception:
            used.discard(e1); used.discard(e2)
    write_diag(os.path.join(DIAG,'precedence_pairs.csv'),rows)

    # 5,000 equivalence pairs. The pair members are mathematically equal but structurally different.
    rows=[]; pid=0
    while pid<5000:
        a,b,c=[rng.randint(10000,99999) for _ in range(3)]
        typ=rng.choice(['+','*'])
        e1=f'({a} + {b}) * {c}' if typ=='+' else f'({a} * {b}) + {c}'
        e2=f'{c} * ({a} + {b})' if typ=='+' else f'{c} + ({a} * {b})'
        try:
            if ev(parse(e1))!=ev(parse(e2)) or e1==e2: continue
            if not (fresh(e1) and fresh(e2)):
                used.discard(e1); used.discard(e2); continue
            rows += [
                row(e1,f'equiv_{pid*2+1:05d}',SEED+91000+pid*2,'equivalence_pair',f'E{pid:05d}',e2,'original'),
                row(e2,f'equiv_{pid*2+2:05d}',SEED+91000+pid*2+1,'equivalence_pair',f'E{pid:05d}',e1,'commutative_swap')
            ]
            pid+=1
        except Exception:
            used.discard(e1); used.discard(e2)
    write_diag(os.path.join(DIAG,'equivalence_pairs.csv'),rows)

    # 10,000 unary edge cases with a deliberately large/structured domain to avoid accidental collisions.
    rows=[]
    for i in range(10000):
        k=i%4
        if k==0:
            x=2000000 + i//4
            e=f'-({x})'
        elif k==1:
            x=2100000 + i//4
            e=f'abs(-{x})'
        elif k==2:
            x=3000 + i//4
            e=f'sqrt({x*x})'
        else:
            x=40 + i//4
            exp=(i//4)%4
            if x==0 and exp==0: exp=1
            e=f'({x if x>=0 else "("+str(x)+")"}) ^ {exp}'
        if not fresh(e):
            # This should never happen with the reserved bands, but keep the generator defensive.
            j=i+100000
            e=f'-({2000000+j})'
            while not fresh(e):
                j+=1; e=f'-({2000000+j})'
        rows.append(row(e,f'unary_{i+1:05d}',SEED+92000+i,'unary_edge_case'))
    write_diag(os.path.join(DIAG,'unary_edge_cases.csv'),rows)

    # 25,000 larger-magnitude expressions.
    rows=[]; i=0
    while i<25000:
        nops=rng.randint(2,6)
        vals=[rng.randint(10000,999999) for _ in range(nops+1)]
        ops=[rng.choice(['+','-','*']) for _ in range(nops)]
        expr=str(vals[0])
        for j,op in enumerate(ops):
            v=vals[j+1]
            if op=='*' and (len(str(abs(v)))>3 or nops>4): v=rng.randint(2,99)
            expr += f' {op} {v}'
        try:
            if not fresh(expr): continue
            rr=row(expr,f'mag_{i+1:05d}',SEED+93000+i,'magnitude_extrapolation')
            if int(rr[7])<5: used.discard(expr); continue
            rows.append(rr); i+=1
        except Exception:
            used.discard(expr)
    write_diag(os.path.join(DIAG,'magnitude_extrapolation.csv'),rows)

    # 10,000 deliberately structured 4–8 operation expressions.
    rows=[]; i=0
    while i<10000:
        a,b,c,d,e,f,g=[rng.randint(500,50000) for _ in range(7)]
        expr=rng.choice([
            f'(({a} + {b}) * {c}) - {d} + {e} * {f} / {g}',
            f'({a} - {b}) * ({c} + {d}) / ({e} + {f})',
            f'(({a} * {b}) + {c}) - ({d} * {e}) + {f}',
            f'{a} + ({b} * ({c} - {d})) / ({e} + {f})',
            f'(({a} - {b}) + ({c} * {d})) * {e} - {f}',
        ])
        if not fresh(expr): continue
        try:
            rr=row(expr,f'struct_{i+1:05d}',SEED+94000+i,'structural_composition')
            if not 4 <= int(rr[5]) <= 8:
                used.discard(expr); continue
            rows.append(rr); i+=1
        except Exception:
            used.discard(expr)
    write_diag(os.path.join(DIAG,'structural_composition.csv'),rows)

    print('diagnostics generated:', {os.path.basename(p):sum(1 for _ in open(p,encoding='utf-8'))-1 for p in [os.path.join(DIAG,x) for x in os.listdir(DIAG) if x.endswith('.csv')]})

if __name__=='__main__': main()
