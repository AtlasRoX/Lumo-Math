import gzip,json,glob
REQ={'id','task','problem','steps','step_labels','final_status','correction','error_type','difficulty','split','semantic','language','dataset_version','bias_profile'}
ids=set()
for p in glob.glob('data/*.jsonl.gz'):
    with gzip.open(p,'rt',encoding='utf-8') as f:
        for line in f:
            r=json.loads(line); assert REQ <= set(r)
            assert len(r['steps'])==len(r['step_labels'])
            assert r['id'] not in ids; ids.add(r['id'])
print('verified',len(ids))
