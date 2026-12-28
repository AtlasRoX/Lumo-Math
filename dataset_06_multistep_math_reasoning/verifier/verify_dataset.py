import gzip,json,glob
REQ={'id','task','problem','steps','answer','semantic','difficulty','split','language','dataset_version','reasoning_mode','bias_profile'}
ids=set()
for p in glob.glob('data/*.jsonl.gz'):
    with gzip.open(p,'rt',encoding='utf-8') as f:
        for line in f:
            r=json.loads(line); assert REQ <= set(r)
            assert r['id'] not in ids; ids.add(r['id'])
print('verified rows',len(ids))
