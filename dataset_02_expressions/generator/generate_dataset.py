#!/usr/bin/env python3
"""Colab/local wrapper for Dataset 02's compiled generator."""
from __future__ import annotations
import argparse, os, subprocess, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=os.path.join(ROOT,'generator','generate_dataset.cpp')
BIN=os.path.join(ROOT,'generator','generate_dataset_cpp')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',default=ROOT)
    ap.add_argument('--seed',type=int,default=20260922)
    ap.add_argument('--skip-compile',action='store_true')
    args=ap.parse_args()
    if not args.skip_compile:
        subprocess.run(['g++','-O3','-std=c++17','-pthread',SRC,'-o',BIN],check=True)
    subprocess.run([BIN,args.out,str(args.seed)],check=True)
if __name__=='__main__':main()
