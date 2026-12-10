import subprocess
from pathlib import Path
if __name__=="__main__":
    subprocess.run(['helm', 'lint', 'infrastructure/helm/local', '-f', 'infrastructure/helm/values.json'],check=True,timeout=120)
