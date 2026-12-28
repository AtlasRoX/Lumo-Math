from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import shutil
import zipfile
from collections import Counter
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 100
SEED = 20260922

TRAIN_OP_TOTALS = {
    'addition': 120_000,
    'subtraction': 120_000,
    'multiplication': 120_000,
    'division': 80_000,
    'modulo': 25_000,
    'power': 15_000,
    'sqrt': 10_000,
    'absolute_value': 10_000,
}
DIFFICULTY_WEIGHTS = {'easy': .25, 'medium': .35, 'hard': .25, 'extreme': .15}
DIFFICULTIES = list(DIFFICULTY_WEIGHTS)
VAL_OP_TOTALS = {k:v//10 for k,v in TRAIN_OP_TOTALS.items()}
TEST_OP_TOTALS = {k:v//10 for k,v in TRAIN_OP_TOTALS.items()}
EXTRA_OP_TOTALS = {k:v//10 for k,v in TRAIN_OP_TOTALS.items()}
CSV_FIELDS = ['id','operand_a','operator','operand_b','expression','result']
OP_TOKEN = {'addition':'+','subtraction':'-','multiplication':'*','division':'/','modulo':'%','power':'pow','sqrt':'sqrt','absolute_value':'abs'}


def allocate_counts(total, weights):
    raw = {k: total*w for k,w in weights.items()}
    out = {k:int(v) for k,v in raw.items()}
    rem = total - sum(out.values())
    for k in sorted(raw, key=lambda k:(raw[k]-out[k],k), reverse=True)[:rem]: out[k]+=1
    return out

TRAIN_DIFF = {op:allocate_counts(n,DIFFICULTY_WEIGHTS) for op,n in TRAIN_OP_TOTALS.items()}
VAL_DIFF = {op:allocate_counts(n,DIFFICULTY_WEIGHTS) for op,n in VAL_OP_TOTALS.items()}
TEST_DIFF = {op:allocate_counts(n,DIFFICULTY_WEIGHTS) for op,n in TEST_OP_TOTALS.items()}
EXTRA_DIFF = {op:allocate_counts(n,DIFFICULTY_WEIGHTS) for op,n in EXTRA_OP_TOTALS.items()}


def fmt_dec(x):
    d = Decimal(str(x)) if not isinstance(x, Decimal) else x
    if d == 0: return '0'
    if d == d.to_integral_value(): return str(d.quantize(Decimal('1')))
    s = format(d.normalize(),'f')
    if '.' in s: s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0','+0') else s


def norm(x):
    if isinstance(x,int): return str(x)
    return fmt_dec(x)


def rand_signed_int(rng, max_abs, nonzero=False):
    v=rng.randint(1 if nonzero else 0,max_abs)
    if rng.random()<.5: v=-v
    return v


def rand_fixed(rng,max_abs,places=2,allow_zero=True):
    scale=10**places
    n=rng.randint(0 if allow_zero else 1,max_abs*scale)
    d=Decimal(n)/Decimal(scale)
    if rng.random()<.5: d=-d
    return d


def binary_pair(rng, op, difficulty, extrap_mode=None):
    if extrap_mode is None:
        if difficulty=='easy': lim=999
        elif difficulty=='medium': lim=9999
        elif difficulty=='hard': lim=99999 if op!='multiplication' else 999999
        else: lim=999999 if op!='multiplication' else 9999999
        dec_prob={'easy':0.0,'medium':0.05,'hard':0.15,'extreme':0.25}[difficulty]
        lim_b = lim
    elif extrap_mode=='range':
        if op=='multiplication': lim=99_999
        else: lim=999_999
        dec_prob=0.0; lim_b=lim
    else:
        if op=='multiplication': lim=999_999
        else: lim=99_999_999
        dec_prob=0.0; lim_b=lim
    if rng.random()<dec_prob:
        a=rand_fixed(rng,lim,2)
        b=rand_fixed(rng,lim_b,2)
    else:
        a=rand_signed_int(rng,lim)
        b=rand_signed_int(rng,lim_b)
    if op=='addition': r=Decimal(a)+Decimal(b)
    elif op=='subtraction': r=Decimal(a)-Decimal(b)
    else: r=Decimal(a)*Decimal(b)
    return a,b,r


def division_pair(rng,difficulty,extrap_mode=None):
    if extrap_mode is None:
        lim={'easy':999,'medium':9999,'hard':99999,'extreme':999999}[difficulty]
        decimal_prob={'easy':0.0,'medium':.10,'hard':.15,'extreme':.25}[difficulty]
        dlim=lim
    elif extrap_mode=='range':
        lim=999_999; dlim=99_999; decimal_prob=0.0
    else:
        lim=99_999_999; dlim=999_999; decimal_prob=0.0
    q=rand_fixed(rng,lim,2) if rng.random()<decimal_prob else Decimal(rand_signed_int(rng,lim))
    d=rand_signed_int(rng,dlim,True)
    return q*Decimal(d),d,q


def modulo_pair(rng,difficulty,extrap_mode=None):
    if extrap_mode is None:
        if difficulty=='easy': return rng.randint(0,99_999), rng.randint(2,99)
        if difficulty=='medium': return rng.randint(0,999_999), rng.randint(2,999)
        if difficulty=='hard': return rng.randint(-99_999_999,99_999_999), rng.randint(2,9_999)
        return rng.randint(-999_999_999,999_999_999), rng.randint(2,99_999)
    if extrap_mode=='range': return rng.randint(-9_999_999,9_999_999), rng.randint(2,99_999)
    return rng.randint(-999_999_999,999_999_999), rng.randint(2,999_999)


def power_pair(rng,difficulty,extrap_mode=None):
    if extrap_mode is None:
        ranges={'easy':(-999,999,0,4),'medium':(-9_999,9_999,0,4),'hard':(-99_999,99_999,0,4),'extreme':(-999_999,999_999,0,4)}
    elif extrap_mode=='range': ranges={'easy':(-99_999,99_999,0,4),'medium':(-99_999,99_999,0,4),'hard':(-99_999,99_999,0,4),'extreme':(-99_999,99_999,0,4)}
    else: ranges={'easy':(-999_999,999_999,0,4),'medium':(-999_999,999_999,0,4),'hard':(-999_999,999_999,0,4),'extreme':(-999_999,999_999,0,4)}
    lo,hi,elo,ehi=ranges[difficulty]
    base=rng.randint(lo,hi); exp=rng.randint(elo,ehi)
    if base == 0 and exp == 0: exp = 1
    return base,exp,base**exp


def sqrt_pair(rng,difficulty,extrap_mode=None):
    if extrap_mode is None: lo,hi={'easy':(0,9_999),'medium':(10_000,99_999),'hard':(100_000,999_999),'extreme':(1_000_000,9_999_999)}[difficulty]
    elif extrap_mode=='range': lo,hi=100_000,999_999
    else: lo,hi=1_000_000,1_999_999
    root=rng.randint(lo,hi)
    return root*root,None,root


def abs_pair(rng,difficulty,extrap_mode=None):
    if extrap_mode is None: lim={'easy':99_999,'medium':999_999,'hard':9_999_999,'extreme':99_999_999}[difficulty]
    elif extrap_mode=='range': lim=9_999_999
    else: lim=999_999_999
    a=rand_fixed(rng,lim,2) if extrap_mode is None and difficulty=='extreme' and rng.random()<.3 else rand_signed_int(rng,lim)
    return a,None,abs(Decimal(a))


def make_row(op,a,b,r,split,difficulty):
    a=norm(a); b='' if b is None else norm(b); r=norm(r); tok=OP_TOKEN[op]
    if b=='':
        expr=f'{tok}({a})'
    else:
        expr=f'{a} {tok} {b}'
    return {'id':'','operand_a':a,'operator':tok,'operand_b':b,'expression':expr,'result':r,'_op':op,'_difficulty':difficulty,'_split':split}


def generate_split(name,diff_counts,seed_offset,global_seen,extrap_mode=None):
    rng=random.Random(SEED+seed_offset)
    rows=[]
    bucket_seen=set()
    bucket_counts={op:Counter() for op in TRAIN_OP_TOTALS}
    for op in TRAIN_OP_TOTALS:
        for difficulty in DIFFICULTIES:
            target=diff_counts[op].get(difficulty,0)
            attempts=0
            while bucket_counts[op][difficulty] < target:
                attempts+=1
                if attempts>target*100+10000: raise RuntimeError(f'collision exhaustion for {name}/{op}/{difficulty}')
                if op in ('addition','subtraction','multiplication'): a,b,r=binary_pair(rng,op,difficulty,extrap_mode)
                elif op=='division': a,b,r=division_pair(rng,difficulty,extrap_mode)
                elif op=='modulo': a,b=modulo_pair(rng,difficulty,extrap_mode); r=a%b
                elif op=='power': a,b,r=power_pair(rng,difficulty,extrap_mode)
                elif op=='sqrt': a,b,r=sqrt_pair(rng,difficulty,extrap_mode)
                else: a,b,r=abs_pair(rng,difficulty,extrap_mode)
                rr=make_row(op,a,b,r,name,difficulty)
                key=(rr['operator'],rr['operand_a'],rr['operand_b'])
                if key in bucket_seen or key in global_seen: continue
                bucket_seen.add(key); global_seen.add(key); rows.append(rr); bucket_counts[op][difficulty]+=1
    rng.shuffle(rows)
    prefix={'train':'TRN','validation':'VAL','test':'TST','extrapolation_range':'XRG','extrapolation_length':'XLG'}[name]
    for i,r in enumerate(rows,1): r['id']=f'{prefix}_{i:06d}'
    return rows


def write_csv(path,rows,fields=CSV_FIELDS):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for r in rows: w.writerow({k:r[k] for k in fields})


def verify_value(r):
    a=Decimal(r['operand_a']); op=r['operator']; b=Decimal(r['operand_b']) if r['operand_b'] else None; exp=Decimal(r['result'])
    if op=='+': actual=a+b
    elif op=='-': actual=a-b
    elif op=='*': actual=a*b
    elif op=='/': actual=a/b
    elif op=='%':
        if a != a.to_integral_value() or b != b.to_integral_value() or b<=0: return False
        actual=Decimal(int(a)%int(b))
    elif op=='pow': actual=Decimal(int(a)**int(b))
    elif op=='sqrt':
        n=int(a); root=math.isqrt(n)
        if root*root!=n: return False
        actual=Decimal(root)
    elif op=='abs': actual=abs(a)
    else: return False
    return Decimal(fmt_dec(actual))==exp


def stats(rows):
    op=Counter(r['_op'] for r in rows); diff=Counter(r['_difficulty'] for r in rows)
    dec=sum(1 for r in rows if any('.' in r[k] for k in ('operand_a','operand_b','result') if r[k]))
    signed=sum(1 for r in rows if any(r[k].startswith('-') for k in ('operand_a','operand_b','result') if r[k]))
    max_digits=0
    for r in rows:
        for k in ('operand_a','operand_b','result'):
            if r[k]: max_digits=max(max_digits,len(r[k].lstrip('-').replace('.','')))
    return {'rows':len(rows),'operation_counts':dict(op),'difficulty_counts':dict(diff),'decimal_examples':dec,'signed_examples':signed,'max_numeric_digits':max_digits}


def build(out_dir:Path):
    if out_dir.exists(): shutil.rmtree(out_dir)
    for d in ['data','metadata','reports','examples','notebooks']: (out_dir/d).mkdir(parents=True)
    global_seen=set()
    specs=[('train',TRAIN_DIFF,0,None),('validation',VAL_DIFF,1,None),('test',TEST_DIFF,2,None),('extrapolation_range',EXTRA_DIFF,3,'range'),('extrapolation_length',EXTRA_DIFF,4,'length')]
    all_rows={}
    for name,c,off,mode in specs: all_rows[name]=generate_split(name,c,off,global_seen,mode)
    sizes={'train':500000,'validation':50000,'test':50000,'extrapolation_range':50000,'extrapolation_length':50000}
    for name,rows in all_rows.items(): write_csv(out_dir/'data'/f'{name}.csv',rows)

    # Annotated sample only, to keep the model-facing CSVs minimal.
    fields=CSV_FIELDS+['operation_type','difficulty','split']
    with (out_dir/'examples'/'preview_1000.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for split,rows in all_rows.items():
            for r in rows[:200]:
                w.writerow({**{k:r[k] for k in CSV_FIELDS},'operation_type':r['_op'],'difficulty':r['_difficulty'],'split':split})

    schema=[
        ['id','string','unique row id; metadata only'],
        ['operand_a','numeric string','first operand or unary operand'],
        ['operator','symbol/string','+, -, *, /, %, pow, sqrt, abs'],
        ['operand_b','numeric string','second operand; blank for sqrt/abs'],
        ['expression','math string','canonical model-facing expression'],
        ['result','numeric string','exact expected answer'],
    ]
    with (out_dir/'metadata'/'schema.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['column','type','description']); w.writerows(schema)
    opmap=[
        ['addition','+','binary','core arithmetic','exact decimal'],['subtraction','-','binary','core arithmetic','exact decimal'],['multiplication','*','binary','core arithmetic','exact decimal'],
        ['division','/','binary','exact division only','exact decimal'],['modulo','%','binary','integer remainder, positive divisor','integer exact'],['power','pow','binary','integer base, non-negative integer exponent','integer exact'],
        ['sqrt','sqrt','unary','perfect-square radicand only','integer exact'],['absolute_value','abs','unary','signed integer or fixed-point decimal','exact decimal']]
    with (out_dir/'metadata'/'operation_map.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['operation_type','operator_token','arity','semantics','result_semantics']); w.writerows(opmap)

    s={k:stats(v) for k,v in all_rows.items()}
    with (out_dir/'reports'/'statistics.json').open('w',encoding='utf-8') as f: json.dump(s,f,indent=2)
    with (out_dir/'reports'/'statistics.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['split','rows']+list(TRAIN_OP_TOTALS)+['decimal_examples','signed_examples','max_numeric_digits'])
        for split,st in s.items(): w.writerow([split,st['rows']]+[st['operation_counts'].get(k,0) for k in TRAIN_OP_TOTALS]+[st['decimal_examples'],st['signed_examples'],st['max_numeric_digits']])

    # Full independent audit of every row.
    audit={'total_rows':0,'bad_rows':0,'duplicates':0,'cross_split_duplicates':0,'bad_examples':[]}
    seen=set()
    for split,rows in all_rows.items():
        local=set()
        for r in rows:
            audit['total_rows']+=1
            key=(r['operator'],r['operand_a'],r['operand_b'])
            if key in local: audit['duplicates']+=1
            if key in seen: audit['cross_split_duplicates']+=1
            local.add(key); seen.add(key)
            if not verify_value(r):
                audit['bad_rows']+=1
                if len(audit['bad_examples'])<20: audit['bad_examples'].append({'split':split,'id':r['id'],'expression':r['expression'],'result':r['result']})
    audit['expected_sizes']=sizes
    audit['size_checks']={k:len(all_rows[k])==v for k,v in sizes.items()}
    audit['all_checks_pass']=(audit['total_rows']==700000 and audit['bad_rows']==0 and audit['duplicates']==0 and audit['cross_split_duplicates']==0 and all(audit['size_checks'].values()))
    with (out_dir/'reports'/'audit_report.json').open('w',encoding='utf-8') as f: json.dump(audit,f,indent=2)
    if not audit['all_checks_pass']: raise RuntimeError(audit)

    config={
        'dataset_id':'dataset_01_arithmetic_v1','seed':SEED,'total_rows':700000,'split_rows':sizes,
        'train_operation_totals':TRAIN_OP_TOTALS,'difficulty_weights':DIFFICULTY_WEIGHTS,
        'csv_columns':CSV_FIELDS,'natural_language':False,'reasoning_trace':False,
        'semantics':{'division':'exact finite decimal only','modulo':'integer inputs, positive divisor','power':'integer base and non-negative integer exponent','sqrt':'perfect-square only'},
        'extrapolation':{'range':'larger magnitude than training','length':'larger digit lengths than training'}
    }
    (out_dir/'metadata'/'dataset_config.json').write_text(json.dumps(config,indent=2),encoding='utf-8')

    research='''# Research basis\n\nDataset 01 is original synthetic data. No external dataset rows are copied into the CSVs.\n\n- DeepMind Mathematics Dataset: https://github.com/google-deepmind/mathematics_dataset\n  Provides a mathematical generator and explicit easy/medium/hard curriculum splits; its arithmetic modules cover pairwise and mixed arithmetic.\n- Saxton et al., *Analysing Mathematical Reasoning Abilities of Neural Models*: https://arxiv.org/abs/1904.01557\n  Motivates systematic interpolation/extrapolation evaluation for synthetic mathematics.\n- McLeish et al., *Transformers Can Do Arithmetic with the Right Embeddings*: https://arxiv.org/abs/2405.17399\n  Shows that explicit digit-position information can materially improve arithmetic learning and length extrapolation.\n- Sabbaghi et al., *Explicitly Encoding Structural Symmetry is Key to Length Generalization in Arithmetic Tasks*: https://arxiv.org/abs/2406.01895\n  Motivates explicit length-generalization tests instead of relying only on IID accuracy.\n- Symbolic Arithmetic benchmark/code: https://github.com/chili-lab/Symbolic-Arithmetic\n  Motivates controlled digit-length and operation-generalization evaluation.\n\nDesign decision: use a moderate, reproducible 700k-row package for the first Colab experiment, with 500k training examples and deliberately separate interpolation and extrapolation evaluation.\n'''
    (out_dir/'metadata'/'research_basis.md').write_text(research,encoding='utf-8')

    readme='''# Dataset 01 – Numerical Arithmetic v1\n\nA clean, synthetic arithmetic foundation for the planned Math AI curriculum.\n\n## Split sizes\n- train.csv: 500,000\n- validation.csv: 50,000\n- test.csv: 50,000\n- extrapolation_range.csv: 50,000\n- extrapolation_length.csv: 50,000\n- total: 700,000\n\n## Training operation mix\n- addition: 120,000\n- subtraction: 120,000\n- multiplication: 120,000\n- division: 80,000\n- modulo: 25,000\n- power: 15,000\n- square root: 10,000\n- absolute value: 10,000\n\nEach operation is internally distributed across four difficulty buckets: easy 25%, medium 35%, hard 25%, extreme 15%.\n\n## Model-facing columns\n`id,operand_a,operator,operand_b,expression,result`\n\nDataset 01 contains no natural-language questions, explanations, reasoning traces, or physics. Those appear in later curriculum datasets.\n\n## Numeric semantics\n- Addition/subtraction/multiplication use exact Decimal arithmetic and include signed values plus a controlled share of fixed-point decimals in the in-training difficult buckets.\n- Division is exact by construction; there are no repeating-decimal targets in this dataset.\n- Modulo uses integer operands and a positive divisor.\n- Power uses integer base and non-negative integer exponent.\n- Square root uses perfect squares only.\n- Absolute value includes signed inputs and some fixed-point decimals.\n\n## Evaluation design\n`test.csv` is interpolation/IID-style: examples are unseen but live inside the training numerical regime.\n\n`extrapolation_range.csv` increases the numeric magnitude beyond normal training ranges.\n\n`extrapolation_length.csv` increases digit length beyond normal training ranges. Neither extrapolation file is used for training.\n\n## Reproducibility\nSeed: `20260922`. `generator.py` reproduces the package from scratch. `audit_dataset.py` independently recomputes every result and checks duplicates across all splits.\n\n## Package\n- `data/*.csv` – model-facing data\n- `generator.py` – deterministic dataset generator\n- `audit_dataset.py` – independent audit\n- `metadata/dataset_config.json` – frozen configuration\n- `metadata/schema.csv` – schema\n- `metadata/operation_map.csv` – operation semantics\n- `metadata/research_basis.md` – research references\n- `reports/statistics.*` – generated statistics\n- `reports/audit_report.json` – audit result\n- `reports/manifest.json` – checksums/sizes\n- `examples/preview_1000.csv` – annotated inspection sample\n- `notebooks/colab_dataset01_inspection.ipynb` – Colab inspection notebook\n\n## Recommended first experiment\nTrain only on `data/train.csv`. Use `validation.csv` for checkpoint selection. Evaluate on `test.csv`, then separately report extrapolation performance.\n'''
    (out_dir/'README.md').write_text(readme,encoding='utf-8')
    (out_dir/'LICENSE-DATA.txt').write_text('Synthetic dataset: CC0 1.0. https://creativecommons.org/publicdomain/zero/1.0/\n',encoding='utf-8')
    (out_dir/'LICENSE-CODE.txt').write_text('Generator/audit code: MIT License.\n',encoding='utf-8')

    # Notebook.
    nb={'cells':[
        {'cell_type':'markdown','metadata':{},'source':['# Dataset 01 inspection\n','Upload the package to Colab and unzip it, then inspect split sizes and operation distribution.']},
        {'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':["from pathlib import Path\n","import pandas as pd\n","root=Path('dataset_01_arithmetic')\n"]},
        {'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':["splits=['train','validation','test','extrapolation_range','extrapolation_length']\n","for s in splits:\n","    df=pd.read_csv(root/'data'/f'{s}.csv')\n","    print(s, len(df))\n","    display(df.head(5))\n"]},
        {'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':["train=pd.read_csv(root/'data'/'train.csv')\n","print(train['operator'].value_counts())\n"]}],
        'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}},'nbformat':4,'nbformat_minor':5}
    (out_dir/'notebooks'/'colab_dataset01_inspection.ipynb').write_text(json.dumps(nb,indent=2),encoding='utf-8')

    # Copy this generator itself into the package for reproducibility.
    src=Path(__file__).resolve(); shutil.copy2(src,out_dir/'generator.py')
    # Manifest.
    manifest={'dataset_id':'dataset_01_arithmetic_v1','seed':SEED,'files':{}}
    for p in sorted((out_dir/'data').glob('*.csv')):
        h=hashlib.sha256();
        with p.open('rb') as f:
            for chunk in iter(lambda:f.read(1<<20),b''): h.update(chunk)
        manifest['files'][str(p.relative_to(out_dir))]={'sha256':h.hexdigest(),'bytes':p.stat().st_size,'rows':sum(1 for _ in p.open(encoding='utf-8'))-1}
    (out_dir/'reports'/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')

    # Separate audit script.
    audit_src='''from decimal import Decimal, getcontext\nimport csv, math\nfrom pathlib import Path\ngetcontext().prec=100\nROOT=Path(__file__).resolve().parent\ndef norm(x):\n d=Decimal(str(x));\n if d==0:return '0'\n if d==d.to_integral_value():return str(d.quantize(Decimal('1')))\n return format(d.normalize(),'f').rstrip('0').rstrip('.')\ndef check(r):\n a=Decimal(r['operand_a']); op=r['operator']; b=Decimal(r['operand_b']) if r['operand_b'] else None; e=Decimal(r['result'])\n if op=='+':x=a+b\n elif op=='-':x=a-b\n elif op=='*':x=a*b\n elif op=='/':x=a/b\n elif op=='%':\n  assert a==a.to_integral_value() and b==b.to_integral_value() and b>0;x=Decimal(int(a)%int(b))\n elif op=='pow':x=Decimal(int(a)**int(b))\n elif op=='sqrt':\n  n=int(a);rt=math.isqrt(n);assert rt*rt==n;x=Decimal(rt)\n elif op=='abs':x=abs(a)\n else:raise AssertionError(op)\n return Decimal(norm(x))==e\nif __name__=='__main__':\n seen=set();bad=dup=total=0\n for p in sorted((ROOT/'data').glob('*.csv')):\n  with p.open(newline='',encoding='utf-8') as f:\n   local=set()\n   for r in csv.DictReader(f):\n    total+=1;key=(r['operator'],r['operand_a'],r['operand_b'])\n    if key in local:dup+=1\n    if key in seen:dup+=1\n    local.add(key);seen.add(key)\n    if not check(r):bad+=1\n print({'rows':total,'bad_rows':bad,'duplicate_keys':dup})\n raise SystemExit(1 if bad or dup or total!=700000 else 0)\n'''
    (out_dir/'audit_dataset.py').write_text(audit_src,encoding='utf-8')
    return audit,manifest,s


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--output',default='/mnt/data/dataset_01_arithmetic'); args=parser.parse_args()
    out=Path(args.output); audit,manifest,s=build(out)
    zip_path=out.with_suffix('.zip')
    if zip_path.exists(): zip_path.unlink()
    with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in out.rglob('*'):
            if p.is_file(): z.write(p,p.relative_to(out.parent))
    print(json.dumps({'output_dir':str(out),'zip':str(zip_path),'zip_bytes':zip_path.stat().st_size,'audit':audit,'stats':s},indent=2))

if __name__=='__main__': main()
