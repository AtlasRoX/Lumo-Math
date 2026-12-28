import argparse,gzip,json,subprocess,tempfile,pathlib
ap=argparse.ArgumentParser();ap.add_argument("jsonl_gz");ap.add_argument("--limit",type=int,default=100);a=ap.parse_args();ok=0
with gzip.open(a.jsonl_gz,"rt",encoding="utf-8") as f:
 for i,line in enumerate(f):
  if i>=a.limit: break
  r=json.loads(line);src="import Mathlib\n\n"+r["input"]["lean4_statement"]+"\n"
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/"Main.lean";p.write_text(src);x=subprocess.run(["lake","env","lean",str(p)],capture_output=True,text=True);ok+=x.returncode==0;print(r["id"],"PASS" if x.returncode==0 else "FAIL")
print("verified",ok)
