"""Check the working tree against a decimal 120 MB hard ceiling. No file is moved or deleted.
Default includes caches, uploads and repo metadata. In CI use --project-only to skip the runner's checkout metadata and dependency caches, which aren't part of the shipped project. Counts files, not a guessed compressed ZIP size.
"""
import argparse,os,stat
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKIP={'.git','.arena','.cache','.local','.mypy_cache','.next','.nox','.npm','.nuxt','.output','.parcel-cache','.playwright-cli','.pytest_cache','.ruff_cache','.svelte-kit','.tox','.turbo','.venv','.vite','__pycache__','build','coverage','dist','node_modules','out','target'}
def measure(root=ROOT,project_only=False):
    logical=allocated=count=0;seen=set()
    def allocation(s):
        inode=(s.st_dev,s.st_ino)
        if inode in seen:return 0
        seen.add(inode);return getattr(s,'st_blocks',(s.st_size+511)//512)*512
    for base,dirs,files in os.walk(root,followlinks=False):
        if project_only:dirs[:]=[x for x in dirs if x not in SKIP]
        allocated+=allocation(os.lstat(base))
        for name in files:
            s=os.lstat(os.path.join(base,name));allocated+=allocation(s)
            if stat.S_ISREG(s.st_mode):logical+=s.st_size;count+=1
    return count,logical,allocated
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--project-only',action='store_true');a=ap.parse_args();count,logical,allocated=measure(project_only=a.project_only);limit=120_000_000
    print(f'{count:,} files · {logical:,} file bytes ({logical/1e6:.2f} MB) · {allocated:,} allocated bytes ({allocated/1e6:.2f} MB) · limit {limit:,}');
    if max(logical,allocated)>=limit:raise SystemExit('OVER BUDGET: archive generated exports outside the workspace before continuing.')
