import subprocess,sys
from pathlib import Path
if __name__=='__main__':
    subprocess.run(['mise','run','quality:gate'],check=True)
    raise SystemExit('Release blocked: independent live platform acceptance evidence must be reviewed; no automatic certification implemented')
