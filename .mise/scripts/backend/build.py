import sys
from pathlib import Path
sys.path.insert(0,str(next(p for p in Path(__file__).resolve().parents if (p/"common.py").exists())))
from common import *
if 'backend' in services():
    owned()
    if M=='k3d':
        image=N+'-backend:dev'; run('docker','build','-t',image,'backend'); run('k3d','image','import',image,'-c',N)
    else: compose('build','backend')
