import gzip,json
# Reference verifier: checks required fields and exact-answer presence.
REQUIRED={"id","task","problem","answer","semantic","dataset_version","split","difficulty","language","bias_profile"}
def verify(path):
    n=0
    with gzip.open(path,"rt",encoding="utf-8") as f:
        for line in f:
            r=json.loads(line); assert REQUIRED <= r.keys(); n+=1
    return n
