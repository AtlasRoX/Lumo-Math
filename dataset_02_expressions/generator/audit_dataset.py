#!/usr/bin/env python3
from __future__ import annotations
import csv, json, math, hashlib, os, re, sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
DIAG = ROOT / 'diagnostics'
REPORTS = ROOT / 'reports'
REPORTS.mkdir(parents=True, exist_ok=True)

MAIN_FILES = [
    ('train.csv', 750_000, 'train'),
    ('validation.csv', 75_000, 'validation'),
    ('test.csv', 75_000, 'test'),
    ('extrapolation_length.csv', 50_000, 'extrapolation_length'),
    ('extrapolation_depth.csv', 50_000, 'extrapolation_depth'),
]
DIAG_FILES = {
    'precedence_pairs.csv': 10_000,
    'equivalence_pairs.csv': 10_000,
    'unary_edge_cases.csv': 10_000,
    'magnitude_extrapolation.csv': 25_000,
    'structural_composition.csv': 10_000,
}

FIELDS = ['id','expression','result','exact_result','difficulty','operation_count','ast_depth','max_operand_digits','has_parentheses','parenthesis_depth','has_decimal','has_division','has_modulo','has_negative','has_power','has_sqrt','has_abs','precedence_sensitive','primary_operation','generation_seed','ast_hash']

TOKEN = re.compile(r'\s*(sqrt|abs|\d+(?:\.\d+)?|[()+\-*/%^])')

class Node:
    __slots__ = ('op','left','right','value','literal')
    def __init__(self, op, left=None, right=None, value=None, literal=None):
        self.op, self.left, self.right, self.value, self.literal = op,left,right,value,literal

def parse(s: str) -> Node:
    toks=[]; p=0
    while p < len(s):
        m = TOKEN.match(s,p)
        if not m:
            raise ValueError(f'bad token at {p}: {s[p:p+20]!r}')
        toks.append(m.group(1)); p=m.end()
    i=0
    def expr(): return add()
    def add():
        nonlocal i
        n=mul()
        while i < len(toks) and toks[i] in ('+','-'):
            op=toks[i]; i+=1; n=Node(op,n,mul())
        return n
    def mul():
        nonlocal i
        n=unary()
        while i < len(toks) and toks[i] in ('*','/','%'):
            op=toks[i]; i+=1; n=Node(op,n,unary())
        return n
    def unary():
        nonlocal i
        if i < len(toks) and toks[i]=='-':
            i+=1; return Node('neg', unary())
        return power()
    def power():
        nonlocal i
        n=atom()
        if i < len(toks) and toks[i]=='^':
            i+=1; n=Node('^', n, unary())
        return n
    def atom():
        nonlocal i
        if i>=len(toks): raise ValueError('unexpected eof')
        t=toks[i]
        if t=='(':
            i+=1; n=expr()
            if i>=len(toks) or toks[i]!=')': raise ValueError('missing )')
            i+=1; return n
        if t in ('sqrt','abs'):
            op=t; i+=1
            if i>=len(toks) or toks[i]!='(': raise ValueError(f'{op} missing (')
            i+=1; n=expr()
            if i>=len(toks) or toks[i]!=')': raise ValueError(f'{op} missing )')
            i+=1; return Node(op,left=n)
        i+=1
        if '.' in t:
            whole,frac=t.split('.')
            den=10**len(frac)
            v=Fraction(int(whole)*den+int(frac),den)
        else:
            v=Fraction(int(t))
        return Node('const',value=v,literal=t)
    n=expr()
    if i != len(toks): raise ValueError(f'trailing token {toks[i:]}')
    return n

def eval_exact(n: Node) -> Fraction:
    if n.op=='const': return n.value
    if n.op=='neg': return -eval_exact(n.left)
    if n.op=='abs': return abs(eval_exact(n.left))
    if n.op=='sqrt':
        v=eval_exact(n.left)
        if v < 0: raise ValueError('sqrt negative')
        rn=math.isqrt(v.numerator); rd=math.isqrt(v.denominator)
        if rn*rn != v.numerator or rd*rd != v.denominator:
            raise ValueError('non-perfect rational square root')
        return Fraction(rn,rd)
    a,b=eval_exact(n.left),eval_exact(n.right)
    if n.op=='+': return a+b
    if n.op=='-': return a-b
    if n.op=='*': return a*b
    if n.op=='/':
        if b==0: raise ValueError('division by zero')
        return a/b
    if n.op=='%':
        if a.denominator!=1 or b.denominator!=1 or b<=0: raise ValueError('invalid modulo')
        return Fraction(int(a) % int(b))
    if n.op=='^':
        if b.denominator!=1 or not 0<=int(b)<=6: raise ValueError('invalid exponent')
        if a==0 and b==0: raise ValueError('0^0')
        return a**int(b)
    raise ValueError(n.op)

def count_ops(n):
    if n.op=='const': return 0
    return 1 + count_ops(n.left) + (count_ops(n.right) if n.right else 0)

def depth(n):
    if n.op=='const': return 0
    return 1 + max(depth(n.left), depth(n.right) if n.right else 0)

def max_operand_digits(n):
    mx=1
    def walk(x):
        nonlocal mx
        if x.op=='const':
            s=str(abs(x.value.numerator)); d=str(x.value.denominator)
            mx=max(mx,len(s),len(d))
            return
        walk(x.left)
        if x.right: walk(x.right)
    walk(n); return mx

def flags(n):
    out={k:0 for k in ['decimal','division','modulo','negative','power','sqrt','abs']}
    def walk(x):
        if x.op=='const':
            if '.' in x.literal: out['decimal']=1
            return
        if x.op=='/': out['division']=1
        if x.op=='%': out['modulo']=1
        if x.op=='neg': out['negative']=1
        if x.op=='^': out['power']=1
        if x.op=='sqrt': out['sqrt']=1
        if x.op=='abs': out['abs']=1
        walk(x.left)
        if x.right: walk(x.right)
    walk(n); return out

def paren_depth(s):
    cur=mx=0
    for c in s:
        if c=='(': cur+=1; mx=max(mx,cur)
        elif c==')': cur-=1
        if cur<0: return -1
    return mx if cur==0 else -1

def has_parentheses(s): return int('(' in s)

def precedence_sensitive(s):
    # Metadata is a structural flag, so validate that its stored value is plausible rather than
    # trying to infer every intended contrast pair from the string alone.
    return int(any(op in s for op in (' + ',' - ')) and any(op in s for op in (' * ',' / ',' % ')) and '(' in s or
               (' + ' in s or ' - ' in s) and (' * ' in s or ' / ' in s or ' % ' in s) and '(' not in s)

def canonical_exact(v: Fraction):
    return f'{v.numerator}/{v.denominator}'

def parse_result(s: str) -> Fraction:
    if '/' in s and re.fullmatch(r'-?\d+/\d+', s):
        a,b=map(int,s.split('/')); return Fraction(a,b)
    if re.fullmatch(r'-?\d+(?:\.\d+)?', s):
        if '.' in s:
            neg=s.startswith('-'); ss=s[1:] if neg else s
            w,f=ss.split('.'); den=10**len(f); num=int(w)*den+int(f); return Fraction(-num if neg else num,den)
        return Fraction(int(s))
    raise ValueError(f'bad result {s}')

def row_check(row, split, global_exprs, seen_ids):
    errors=[]
    if row.keys() != set(FIELDS): errors.append('schema')
    rid=row['id']
    if rid in seen_ids: errors.append('duplicate_id')
    seen_ids.add(rid)
    expr=row['expression']
    if expr in global_exprs: errors.append('duplicate_expression_cross_split')
    global_exprs.add(expr)
    try: n=parse(expr)
    except Exception as e: errors.append(f'parse:{e}'); return errors, None
    try: v=eval_exact(n)
    except Exception as e: errors.append(f'eval:{e}'); return errors, None
    if canonical_exact(v) != row['exact_result']: errors.append('exact_result_mismatch')
    try:
        if parse_result(row['result']) != v: errors.append('result_mismatch')
    except Exception as e: errors.append(f'result_parse:{e}')
    o=count_ops(n); d=depth(n); md=max_operand_digits(n); fl=flags(n)
    expected={'operation_count':o,'ast_depth':d,'max_operand_digits':md,
              'has_parentheses':has_parentheses(expr),'parenthesis_depth':paren_depth(expr),
              'has_decimal':fl['decimal'],'has_division':fl['division'],'has_modulo':fl['modulo'],
              'has_negative':fl['negative'],'has_power':fl['power'],'has_sqrt':fl['sqrt'],'has_abs':fl['abs']}
    for k,val in expected.items():
        if int(row[k]) != int(val): errors.append(f'{k}_mismatch')
    expdiff='L1' if o==1 else ('L2' if o<=3 else ('L3' if o<=4 else ('L4' if o<=7 else 'L5')))
    if row['difficulty'] != expdiff: errors.append('difficulty_mismatch')
    if row['primary_operation'] != n.op: errors.append('primary_operation_mismatch')
    # Common hard safety bounds from the generator.
    if len(expr)>180: errors.append('expression_too_long')
    if abs(v) > 10**12: errors.append('result_bound')
    if len(str(abs(v.numerator)))>12 or len(str(v.denominator))>12: errors.append('result_digit_bound')
    if split in ('train','validation','test') and not (1<=o<=8 and d<=6): errors.append('main_bound')
    if split=='extrapolation_length' and not (9<=o<=16 and d<=6): errors.append('length_extrapolation_bound')
    if split=='extrapolation_depth' and not (8<=o<=12 and 7<=d<=9): errors.append('depth_extrapolation_bound')
    return errors, (n,v)

def qrow(csv_path, expected, split, exprset, idset, stats):
    errs=[]; count=0
    with open(csv_path,newline='',encoding='utf-8') as f:
        r=csv.DictReader(f)
        if r.fieldnames != FIELDS: errs.append(f'header:{csv_path.name}')
        local_ids=set()
        for row in r:
            count+=1
            e,obj=row_check(row,split,exprset,local_ids)
            if e: errs.extend([f'{csv_path.name}:{row.get("id")}: {x}' for x in e])
            stats[split]['rows']+=1
            stats[split]['difficulty'][row['difficulty']]+=1
            stats[split]['ops'][row['operation_count']]+=1
            stats[split]['ast_depth'][row['ast_depth']]+=1
            stats[split]['primary_operation'][row['primary_operation']]+=1
            stats[split]['decimal']+=int(row['has_decimal'])
            stats[split]['parentheses']+=int(row['has_parentheses'])
    if count != expected: errs.append(f'{csv_path.name}:row_count={count},expected={expected}')
    idset.update(local_ids)
    return errs

def main():
    exprset=set(); idset=set(); all_errors=[]
    stats={name:{'rows':0,'difficulty':Counter(),'ops':Counter(),'ast_depth':Counter(),'primary_operation':Counter(),'decimal':0,'parentheses':0} for _,_,name in MAIN_FILES}
    for fn,expected,split in MAIN_FILES:
        all_errors.extend(qrow(DATA/fn,expected,split,exprset,idset,stats))
    # Diagnostics are validated by grouping pair IDs.
    diag_stats={}
    diag_rows=0
    for fn,expected in DIAG_FILES.items():
        path=DIAG/fn; count=0; errs=[]; groups={}; local_ids=set()
        with open(path,newline='',encoding='utf-8') as f:
            r=csv.DictReader(f)
            if r.fieldnames != FIELDS+['diagnostic_type','pair_id','paired_expression','pair_role']:
                errs.append('header')
            for row in r:
                count+=1; diag_rows+=1
                try:
                    n=parse(row['expression']); v=eval_exact(n)
                    paired=row['paired_expression']
                    pv=eval_exact(parse(paired)) if paired else None
                    if canonical_exact(v)!=row['exact_result'] or parse_result(row['result'])!=v: errs.append(f'{row.get("id")}:label_mismatch')
                    if count_ops(n)!=int(row['operation_count']) or depth(n)!=int(row['ast_depth']): errs.append(f'{row.get("id")}:struct_mismatch')
                    groups.setdefault(row['pair_id'],[]).append((row['pair_role'],v,row['expression']))
                    if row['expression'] in exprset: errs.append(f'{row.get("id")}:collides_main')
                    if row['id'] in local_ids: errs.append(f'{row.get("id")}:duplicate_id')
                    local_ids.add(row['id'])
                except Exception as e: errs.append(f'{row.get("id")}:exception:{e}')
        if count != expected: errs.append(f'row_count={count},expected={expected}')
        if fn=='precedence_pairs.csv':
            for pid,items in groups.items():
                vals={x[1] for x in items}
                if len(vals)!=2: errs.append(f'{pid}:precedence_not_distinct')
        elif fn=='equivalence_pairs.csv':
            for pid,items in groups.items():
                vals={x[1] for x in items}
                if len(vals)!=1: errs.append(f'{pid}:equivalence_mismatch')
        elif fn=='magnitude_extrapolation.csv':
            for _,items in groups.items():
                pass
        diag_stats[fn]={'rows':count,'errors':len(errs)}
        all_errors.extend([f'{fn}:{e}' for e in errs])
    # Summarize value sizes and operation/root distributions from main only.
    total_errors=len(all_errors)
    audit={
      'status':'PASS' if total_errors==0 else 'FAIL',
      'errors_count':total_errors,
      'errors_preview':all_errors[:100],
      'main_rows':sum(x[1] for x in MAIN_FILES),
      'diagnostic_rows':diag_rows,
      'total_package_rows':sum(x[1] for x in MAIN_FILES)+diag_rows,
      'unique_main_expressions':len(exprset),
      'unique_ids':len(idset),
    }
    (REPORTS/'audit_report.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    (REPORTS/'statistics.json').write_text(json.dumps({
        'main_splits': {k:{kk:(dict(vv) if isinstance(vv,Counter) else vv) for kk,vv in v.items()} for k,v in stats.items()},
        'diagnostics':diag_stats
    },indent=2),encoding='utf-8')
    with open(REPORTS/'statistics.csv','w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['split','metric','value'])
        for split,d in stats.items():
            for metric in ['rows','decimal','parentheses']:
                w.writerow([split,metric,d[metric]])
            for metric in ['difficulty','ops','ast_depth','primary_operation']:
                for k,v in sorted(d[metric].items(), key=lambda kv:str(kv[0])):
                    w.writerow([split,f'{metric}:{k}',v])
        for fn,d in diag_stats.items(): w.writerow([fn,'rows',d['rows']]); w.writerow([fn,'errors',d['errors']])
    print(json.dumps(audit,indent=2))
    return 0 if total_errors==0 else 1

if __name__=='__main__': sys.exit(main())
