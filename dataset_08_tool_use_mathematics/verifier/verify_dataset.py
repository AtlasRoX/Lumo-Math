import gzip,json,glob
REQ={'id','task','problem','plan','tool_call','tool_result','final_answer','tool_label','expected_tool','tool_required','failure_mode','difficulty','split','semantic','language','dataset_version','bias_profile'}
ids=set()
for p in glob.glob('data/*.jsonl.gz'):
    with gzip.open(p,'rt',encoding='utf-8') as f:
        for line in f:
            r=json.loads(line); assert REQ <= set(r)
            assert r['id'] not in ids; ids.add(r['id'])
print('verified rows',len(ids))
