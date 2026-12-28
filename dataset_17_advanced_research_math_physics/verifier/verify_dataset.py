#!/usr/bin/env python3
import argparse,glob,subprocess
p=argparse.ArgumentParser();p.add_argument("root");a=p.parse_args()
for f in sorted(glob.glob(a.root+"/data/**/*.jsonl.zst",recursive=True)):
 r=subprocess.run(["zstd","-q","-t",f]);print(f,"PASS" if r.returncode==0 else "FAIL")
