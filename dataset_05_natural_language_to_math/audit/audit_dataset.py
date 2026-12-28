import gzip,json,glob
required={"id","task","problem","answer","semantic","dataset_version","split","difficulty","language","bias_profile"}
seen=set()
for p in glob.glob("data/*.jsonl.gz"):
    with gzip.open(p,"rt",encoding="utf-8") as f:
        for line in f:
            r=json.loads(line)
            assert required <= r.keys()
            assert r["id"] not in seen
            seen.add(r["id"])
print("audit_pass", len(seen))
